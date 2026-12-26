// The window around the book. It shows the pages in content\ through WebView2 and
// never lets a page reach the internet; everything the reader sees and uses for
// studying (progress, bookmarks, notes) is in app/web/study.js.
//
//   BookStudyGuide.exe                                normal start
//   BookStudyGuide.exe --test report.json [shotsDir]  open every page, report, quit
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Linq;
using System.Text;
using System.Threading.Tasks;
using System.Web.Script.Serialization;
using System.Windows.Forms;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;

namespace StudyGuide
{
    static class Program
    {
        // ".example" is reserved: this name can never be a real site. The readers'
        // notes are stored under it, so it must not change after publishing.
        public const string Host = "book.example";
        public const string Home = "https://" + Host + "/index.html";
        public static readonly string AppDir = AppDomain.CurrentDomain.BaseDirectory;
        public static readonly string Content = Path.Combine(AppDir, "content");
        public static readonly string DataDir = Path.Combine(
            Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
            Path.GetFileNameWithoutExtension(Application.ExecutablePath));

        [STAThread]
        static int Main(string[] args)
        {
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            if (args.Length >= 2 && args[0] == "--test")
            {
                var test = new TestForm(args[1], args.Length > 2 ? args[2] : null);
                Application.Run(test);
                return test.ExitCode;
            }
            Application.Run(new BookForm());
            return 0;
        }

        public static bool IsLocal(string uri)
        {
            return Uri.TryCreate(uri, UriKind.Absolute, out var u)
                && u.Scheme == "https" && u.Host == Host;
        }

        // Shared by the reader's window and the test, so the test sees the same rules.
        public static async Task Prepare(WebView2 view, CoreWebView2Environment env, Action<string> blocked)
        {
            await view.EnsureCoreWebView2Async(env);
            var core = view.CoreWebView2;
            var s = core.Settings;
            s.AreDevToolsEnabled = Debugger.IsAttached;
            s.IsStatusBarEnabled = false;
            s.IsZoomControlEnabled = false;          // study.js owns the text size and remembers it
            s.IsPasswordAutosaveEnabled = false;
            s.IsGeneralAutofillEnabled = false;
            s.IsReputationCheckingRequired = false;  // only the book's own files are shown
            core.SetVirtualHostNameToFolderMapping(Host, Content, CoreWebView2HostResourceAccessKind.Deny);
            core.PermissionRequested += (o, e) =>
            {
                // the only permission the book needs: its "copy" buttons
                if (e.PermissionKind != CoreWebView2PermissionKind.ClipboardRead) e.State = CoreWebView2PermissionState.Deny;
            };
            core.AddWebResourceRequestedFilter("*", CoreWebView2WebResourceContext.All);
            core.WebResourceRequested += (o, e) =>
            {
                var uri = e.Request.Uri;
                if (IsLocal(uri) || !(uri.StartsWith("http:") || uri.StartsWith("https:"))) return;
                blocked?.Invoke(uri);
                e.Response = env.CreateWebResourceResponse(null, 403, "Offline", "");
            };
        }
    }

    sealed class BookForm : Form
    {
        readonly WebView2 view = new WebView2 { Dock = DockStyle.Fill };
        static string PlacementFile => Path.Combine(Program.DataDir, "window.txt");

        public BookForm()
        {
            Text = Application.ProductName;
            Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath);
            MinimumSize = new Size(480, 400);
            RestorePlacement();
            Controls.Add(view);
            Load += async (o, e) => await Start();
            FormClosing += (o, e) => SavePlacement();
        }

        async Task Start()
        {
            if (!File.Exists(Path.Combine(Program.Content, "index.html")))
            {
                MessageBox.Show(this,
                    "پوشه متن کتاب (content) کنار برنامه نیست. همه پوشه برنامه باید با هم بماند؛ برنامه را دوباره نصب یا کپی کنید.",
                    Text, MessageBoxButtons.OK, MessageBoxIcon.Error, MessageBoxDefaultButton.Button1,
                    MessageBoxOptions.RtlReading | MessageBoxOptions.RightAlign);
                Close();
                return;
            }
            try
            {
                var env = await CoreWebView2Environment.CreateAsync(null, Path.Combine(Program.DataDir, "WebView2"));
                await Program.Prepare(view, env, null);
            }
            catch (WebView2RuntimeNotFoundException)
            {
                var answer = MessageBox.Show(this,
                    "این برنامه به «Microsoft Edge WebView2 Runtime» نیاز دارد که روی این رایانه نیست.\n\nصفحه دریافت آن باز شود؟",
                    Text, MessageBoxButtons.YesNo, MessageBoxIcon.Information, MessageBoxDefaultButton.Button1,
                    MessageBoxOptions.RtlReading | MessageBoxOptions.RightAlign);
                if (answer == DialogResult.Yes) OpenOutside("https://go.microsoft.com/fwlink/p/?LinkId=2124703");
                Close();
                return;
            }
            var core = view.CoreWebView2;
            core.DocumentTitleChanged += (o, e) => Text = core.DocumentTitle;
            core.NavigationStarting += (o, e) =>
            {
                if (Program.IsLocal(e.Uri)) return;
                e.Cancel = true;
                OpenOutside(e.Uri);
            };
            core.NewWindowRequested += (o, e) =>
            {
                e.Handled = true;
                if (Program.IsLocal(e.Uri)) core.Navigate(e.Uri); else OpenOutside(e.Uri);
            };
            core.Navigate(Program.Home);
            view.Focus();
        }

        // A link out of the book opens in the reader's browser, never inside the app.
        static void OpenOutside(string uri)
        {
            if (!Uri.TryCreate(uri, UriKind.Absolute, out var u)) return;
            if (u.Scheme != "https" && u.Scheme != "http" && u.Scheme != "mailto") return;
            try { Process.Start(new ProcessStartInfo(u.AbsoluteUri) { UseShellExecute = true }); }
            catch (System.ComponentModel.Win32Exception) { /* no browser: nothing to open */ }
        }

        void SavePlacement()
        {
            try
            {
                var b = WindowState == FormWindowState.Normal ? Bounds : RestoreBounds;
                Directory.CreateDirectory(Program.DataDir);
                File.WriteAllText(PlacementFile, string.Join(",", b.X, b.Y, b.Width, b.Height,
                    WindowState == FormWindowState.Maximized ? 1 : 0));
            }
            catch (IOException) { }
            catch (UnauthorizedAccessException) { }
        }

        void RestorePlacement()
        {
            var area = Screen.PrimaryScreen.WorkingArea;
            StartPosition = FormStartPosition.Manual;
            Size = new Size(Math.Min(1280, area.Width * 9 / 10), Math.Min(900, area.Height * 9 / 10));
            Location = new Point(area.X + (area.Width - Width) / 2, area.Y + (area.Height - Height) / 2);
            try
            {
                var v = File.ReadAllText(PlacementFile).Split(',').Select(int.Parse).ToArray();
                var b = new Rectangle(v[0], v[1], v[2], v[3]);
                // a monitor may be gone since last time: keep the title bar reachable
                if (b.Width >= 300 && b.Height >= 300 && Screen.AllScreens.Any(
                        s => s.WorkingArea.IntersectsWith(new Rectangle(b.X + 50, b.Y, b.Width - 100, 30))))
                    Bounds = b;
                if (v[4] == 1) WindowState = FormWindowState.Maximized;
            }
            catch (Exception e) when (e is IOException || e is FormatException || e is OverflowException
                                      || e is IndexOutOfRangeException || e is UnauthorizedAccessException) { }
        }
    }

    // Opens every page as a reader would, four at a time, and writes what it found.
    // tools/build_app.py decides from the report whether the build is good.
    sealed class TestForm : Form
    {
        const int Lanes = 4;
        readonly string report, shots;
        readonly List<object> results = new List<object>();
        public int ExitCode = 1;

        public TestForm(string report, string shots)
        {
            this.report = report;
            this.shots = shots;
            ShowInTaskbar = false;
            FormBorderStyle = FormBorderStyle.None;
            StartPosition = FormStartPosition.Manual;
            Location = new Point(-20000, -20000);
            ClientSize = new Size(1366 * Lanes, 900);
            Load += async (o, e) =>
            {
                try { await Run(); ExitCode = 0; }
                catch (Exception x) { File.WriteAllText(report + ".error.txt", x.ToString(), Encoding.UTF8); }
                Close();
            };
        }

        async Task Run()
        {
            var data = Path.Combine(Path.GetTempPath(), "study-guide-test-" + Guid.NewGuid().ToString("N"));
            var options = new CoreWebView2EnvironmentOptions("--disable-features=CalculateNativeWinOcclusion");
            var env = await CoreWebView2Environment.CreateAsync(null, data, options);
            var pages = new Queue<string>(Directory.GetFiles(Program.Content, "*.html", SearchOption.AllDirectories)
                .Select(f => f.Substring(Program.Content.Length + 1).Replace('\\', '/')).OrderBy(p => p, StringComparer.Ordinal));
            await Task.WhenAll(Enumerable.Range(0, Math.Min(Lanes, pages.Count)).Select(i => Lane(i, env, pages)));
            var json = new JavaScriptSerializer { MaxJsonLength = int.MaxValue };
            File.WriteAllText(report, json.Serialize(results), new UTF8Encoding(false));
        }

        async Task Lane(int index, CoreWebView2Environment env, Queue<string> pages)
        {
            var view = new WebView2 { Bounds = new Rectangle(1366 * index, 0, 1366, 900) };
            Controls.Add(view);
            var blocked = new List<string>();
            await Program.Prepare(view, env, blocked.Add);
            var json = new JavaScriptSerializer();
            while (pages.Count > 0)
            {
                var page = pages.Dequeue();
                blocked.Clear();
                var url = "https://" + Program.Host + "/" + string.Join("/", page.Split('/').Select(Uri.EscapeDataString));
                var arrived = new TaskCompletionSource<bool>();
                EventHandler<CoreWebView2NavigationCompletedEventArgs> done = (o, e) => arrived.TrySetResult(e.IsSuccess);
                view.CoreWebView2.NavigationCompleted += done;
                view.CoreWebView2.Navigate(url);
                await Task.WhenAny(arrived.Task, Task.Delay(60000));
                view.CoreWebView2.NavigationCompleted -= done;
                object state = null;
                for (var i = 0; i < 3000 && state == null; i++)     // at most five minutes: a long chapter with many equations needs it
                {
                    state = json.DeserializeObject(await view.CoreWebView2.ExecuteScriptAsync(
                        "window.study && window.study.report ? window.study.report() : null"));
                    if (state == null) await Task.Delay(100);
                }
                if (shots != null)
                {
                    Directory.CreateDirectory(shots);
                    using (var file = File.Create(Path.Combine(shots, page.Replace('/', '_') + ".png")))
                        await view.CoreWebView2.CapturePreviewAsync(CoreWebView2CapturePreviewImageFormat.Png, file);
                }
                results.Add(new Dictionary<string, object> {
                    { "page", page }, { "loaded", arrived.Task.IsCompleted && arrived.Task.Result },
                    { "state", state }, { "blocked", blocked.ToArray() } });
            }
        }
    }
}

// The window around the book: a UWP app. It shows the pages in content\ through
// WebView2 and never lets a page reach the internet; everything the reader sees and
// uses for studying (progress, bookmarks, notes) is in app/web/study.js.
//
// Started with the argument --test (tools/build_app.py does this) it opens every
// page, writes report.json and pictures into its own LocalState\test, and quits.
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;
using Microsoft.UI.Xaml.Controls;
using Microsoft.Web.WebView2.Core;
using Windows.ApplicationModel;
using Windows.ApplicationModel.Activation;
using Windows.Data.Json;
using Windows.Foundation;
using Windows.Storage;
using Windows.System;
using Windows.UI.Popups;
using Windows.UI.ViewManagement;
using Windows.UI.Xaml;
using Windows.UI.Xaml.Controls;

namespace StudyGuide
{
    static class Program
    {
        [MTAThread]
        static void Main() => Application.Start(_ => new App());
    }

    static class Book
    {
        // ".example" is reserved: this name can never be a real site. The readers'
        // notes are stored under it, so it must not change after publishing.
        public const string Host = "book.example";
        public const string Home = "https://" + Host + "/index.html";
        public static readonly string Content = Path.Combine(Package.Current.InstalledLocation.Path, "content");

        public static bool IsLocal(string uri)
        {
            return Uri.TryCreate(uri, UriKind.Absolute, out var u)
                && u.Scheme == "https" && u.Host == Host;
        }

        public static string FirstPage(string uri)
        {
            if (!IsLocal(uri)) return uri;
            var u = new UriBuilder(uri);
            if (!u.Path.EndsWith("/")) return uri;
            u.Path += "index.html";
            return u.Uri.AbsoluteUri;
        }

        // Shared by the reader's window and the test, so the test sees the same rules.
        public static async Task Prepare(WebView2 view, Action<string> blocked)
        {
            await view.EnsureCoreWebView2Async();
            var core = view.CoreWebView2 ?? throw new InvalidOperationException("WebView2 did not start");
            var s = core.Settings;
            s.AreDevToolsEnabled = false;
            s.IsStatusBarEnabled = false;
            s.IsZoomControlEnabled = false;          // study.js owns the text size and remembers it
            s.IsPasswordAutosaveEnabled = false;
            s.IsGeneralAutofillEnabled = false;
            s.IsReputationCheckingRequired = false;  // only the book's own files are shown
            core.SetVirtualHostNameToFolderMapping(Host, Content, CoreWebView2HostResourceAccessKind.Deny);
            // The book's title and, once Quarto's script has run, every link to a first page
            // name only a folder. A web server answers with its index.html; here nobody does.
            core.NavigationStarting += (o, e) =>
            {
                var page = FirstPage(e.Uri);
                if (page == e.Uri) return;
                e.Cancel = true;
                core.Navigate(page);
            };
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
                e.Response = core.Environment.CreateWebResourceResponse(null, 403, "Offline", "");
            };
        }
    }

    sealed partial class App : Application
    {
        bool started;

        public App()
        {
            // what follows an await must come back to the window's thread; set here and not
            // in OnLaunched, because an async method puts the old context back
            SynchronizationContext.SetSynchronizationContext(
                new DispatcherQueueSynchronizationContext(DispatcherQueue.GetForCurrentThread()));
        }

        protected override async void OnLaunched(LaunchActivatedEventArgs e)
        {
            if (started) { Window.Current.Activate(); return; }     // started again from the Start menu
            started = true;
            if (e.Arguments == "--test") await new PageTest().Run();
            else await new Reader().Start();
        }
    }

    // Progress, bookmarks and notes, written at every change. Windows ends a UWP app as soon
    // as its window closes; what WebView2 has not yet written by then would be lost.
    static class Saved
    {
        static readonly string file = Path.Combine(ApplicationData.Current.LocalFolder.Path, "study.json");

        public static void Write(string text)
        {
            if (!JsonObject.TryParse(text, out _)) return;
            try
            {
                File.WriteAllText(file + ".part", text);
                File.Move(file + ".part", file, true);        // never half a file
            }
            catch (IOException) { /* disk full: localStorage still has it */ }
        }

        public static string Read()
        {
            try { var text = File.ReadAllText(file); return JsonObject.TryParse(text, out _) ? text : null; }
            catch (IOException) { return null; }              // the first start
        }
    }

    sealed class Reader
    {
        readonly WebView2 view = new WebView2();

        public async Task Start()
        {
            // only the first start: afterwards Windows remembers the size the reader chose
            ApplicationView.PreferredLaunchViewSize = new Size(1280, 900);
            var window = ApplicationView.GetForCurrentView();
            window.SetPreferredMinSize(new Size(480, 400));
            Window.Current.Content = view;
            Window.Current.Activate();
            if (!HasRuntime()) { await OfferRuntime(); return; }

            await Book.Prepare(view, null);
            var core = view.CoreWebView2;
            // Windows adds the app's own name after this title
            core.DocumentTitleChanged += (o, e) =>
                window.Title = core.DocumentTitle == Package.Current.DisplayName ? "" : core.DocumentTitle;
            core.NavigationStarting += (o, e) =>
            {
                if (Book.IsLocal(e.Uri)) return;
                e.Cancel = true;
                OpenOutside(e.Uri);
            };
            core.NewWindowRequested += (o, e) =>
            {
                e.Handled = true;
                if (Book.IsLocal(e.Uri)) core.Navigate(e.Uri); else OpenOutside(e.Uri);
            };
            core.WebMessageReceived += (o, e) => { if (Book.IsLocal(e.Source)) Saved.Write(e.TryGetWebMessageAsString()); };
            var saved = Saved.Read();
            if (saved != null)
                await core.AddScriptToExecuteOnDocumentCreatedAsync(
                    "window.studySaved = " + JsonValue.CreateStringValue(saved).Stringify() + ";");
            core.Navigate(Book.Home);
            view.Focus(FocusState.Programmatic);
        }

        static bool HasRuntime()
        {
            try { return !string.IsNullOrEmpty(CoreWebView2Environment.GetAvailableBrowserVersionString()); }
            catch (Exception) { return false; }
        }

        static async Task OfferRuntime()
        {
            var ask = new MessageDialog(
                "این برنامه به «Microsoft Edge WebView2 Runtime» نیاز دارد که روی این رایانه نیست.\n\nصفحه دریافت آن باز شود؟");
            var yes = new UICommand("بله");
            ask.Commands.Add(yes);
            ask.Commands.Add(new UICommand("خیر"));
            ask.CancelCommandIndex = 1;
            var answer = await ask.ShowAsync();
            if (answer.Label == yes.Label)
                await Launcher.LaunchUriAsync(new Uri("https://go.microsoft.com/fwlink/p/?LinkId=2124703"));
            Application.Current.Exit();
        }

        // A link out of the book opens in the reader's browser, never inside the app.
        static async void OpenOutside(string uri)
        {
            if (!Uri.TryCreate(uri, UriKind.Absolute, out var u)) return;
            if (u.Scheme != "https" && u.Scheme != "http" && u.Scheme != "mailto") return;
            try { await Launcher.LaunchUriAsync(u); }
            catch (Exception) { /* no browser: nothing to open */ }
        }
    }

    // Opens every page as a reader would, four at a time, and writes what it found.
    // tools/build_app.py decides from the report whether the build is good.
    sealed class PageTest
    {
        const int Lanes = 4;
        readonly string folder = Path.Combine(ApplicationData.Current.LocalFolder.Path, "test");
        readonly List<string> results = new List<string>();
        readonly Canvas canvas = new Canvas();

        static string Quote(string text) => JsonValue.CreateStringValue(text).Stringify();

        public async Task Run()
        {
            Directory.CreateDirectory(folder);
            try
            {
                Window.Current.Content = canvas;
                Window.Current.Activate();
                var pages = new Queue<string>(Directory.GetFiles(Book.Content, "*.html", SearchOption.AllDirectories)
                    .Select(f => f.Substring(Book.Content.Length + 1).Replace('\\', '/')).OrderBy(p => p, StringComparer.Ordinal));
                await Task.WhenAll(Enumerable.Range(0, Math.Min(Lanes, pages.Count)).Select(i => Lane(i, pages)));
                Finish("report.json", "[" + string.Join(",\n", results) + "]");
            }
            catch (Exception x) { Finish("error.txt", x.ToString()); }
            Application.Current.Exit();
        }

        void Finish(string name, string text)        // the build tool waits for the name: never half a file
        {
            var part = Path.Combine(folder, "part");
            File.WriteAllText(part, text);
            File.Move(part, Path.Combine(folder, name), true);
        }

        async Task Lane(int index, Queue<string> pages)
        {
            var view = new WebView2 { Width = 1366, Height = 900 };
            Canvas.SetLeft(view, 1366 * index);
            canvas.Children.Add(view);
            var blocked = new List<string>();
            await Book.Prepare(view, blocked.Add);
            while (pages.Count > 0)
            {
                var page = pages.Dequeue();
                blocked.Clear();
                var url = "https://" + Book.Host + "/" + string.Join("/", page.Split('/').Select(Uri.EscapeDataString));
                var arrived = new TaskCompletionSource<bool>();
                TypedEventHandler<CoreWebView2, CoreWebView2NavigationCompletedEventArgs> done =
                    (o, e) => arrived.TrySetResult(e.IsSuccess);
                view.CoreWebView2.NavigationCompleted += done;
                view.CoreWebView2.Navigate(url);
                await Task.WhenAny(arrived.Task, Task.Delay(60000));
                view.CoreWebView2.NavigationCompleted -= done;
                var state = "null";
                for (var i = 0; i < 3000 && state == "null"; i++)     // at most five minutes: a long chapter with many equations needs it
                {
                    state = await view.CoreWebView2.ExecuteScriptAsync(
                        "window.study && window.study.report ? window.study.report() : null");
                    if (state == "null") await Task.Delay(100);
                }
                var home = await StorageFolder.GetFolderFromPathAsync(folder);
                var shot = await home.CreateFileAsync(page.Replace('/', '_') + ".png", CreationCollisionOption.ReplaceExisting);
                using (var stream = await shot.OpenAsync(FileAccessMode.ReadWrite))
                    await view.CoreWebView2.CapturePreviewAsync(CoreWebView2CapturePreviewImageFormat.Png, stream);
                var loaded = arrived.Task.IsCompleted && arrived.Task.Result;
                var links = new List<string>();
                await Click(view, "document.querySelector('.sidebar-title a')", links);
                await Click(view, "[...document.querySelectorAll('a.sidebar-link')].find(a => a.pathname.endsWith('/'))", links);
                results.Add("{\"page\":" + Quote(page) + ",\"loaded\":" + (loaded ? "true" : "false")
                    + ",\"state\":" + state + ",\"blocked\":[" + string.Join(",", blocked.Select(Quote))
                    + "],\"links\":[" + string.Join(",", links) + "]}");
            }
        }

        // Clicks a link as a reader would, and notes where it leads and what was opened.
        static async Task Click(WebView2 view, string link, List<string> links)
        {
            var core = view.CoreWebView2;
            var to = await core.ExecuteScriptAsync("(() => { const a = " + link
                + "; if (!a) return null; window.left = true; const to = a.href; a.click(); return to; })()");
            if (to == "null") return;
            var got = "null";
            for (var i = 0; i < 300 && got == "null"; i++)        // at most half a minute
            {
                await Task.Delay(100);
                got = await core.ExecuteScriptAsync(
                    "!window.left && window.study && document.readyState === 'complete' ? location.href : null");
            }
            var wanted = Quote(Book.FirstPage(JsonValue.Parse(to).GetString()));
            links.Add("{\"to\":" + wanted + ",\"got\":" + got + "}");
        }
    }
}

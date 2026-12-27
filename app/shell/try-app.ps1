# Installs the app from a folder and starts it, as tools/build_app.py does for its test.
#   -Folder  the folder with AppxManifest.xml     -Name  Package/Identity/Name in it
#   -Argument  passed to the app                  -Remove  uninstall it instead
# Needs Developer Mode (Windows Settings). Prints "<package family name> <process id>".
param([string]$Folder, [Parameter(Mandatory)][string]$Name, [string]$Argument = "", [switch]$Remove)
$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"
if ($Remove) { Get-AppxPackage -Name $Name | Remove-AppxPackage; return }
Add-AppxPackage -Register (Join-Path $Folder "AppxManifest.xml")
$family = (Get-AppxPackage -Name $Name).PackageFamilyName
Add-Type @'
using System; using System.Runtime.InteropServices;
[ComImport, Guid("2e941141-7f97-4756-ba1d-9decde894a3d"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface IActivator { void ActivateApplication([MarshalAs(UnmanagedType.LPWStr)] string id,
    [MarshalAs(UnmanagedType.LPWStr)] string arguments, int options, out uint process); }
[ComImport, Guid("45BA127D-10A8-46EA-8AB7-56EA9078943C")] class Activator {}
public static class Start { public static uint App(string id, string arguments) {
    uint process; ((IActivator)new Activator()).ActivateApplication(id, arguments, 0, out process); return process; } }
'@
"$family $([Start]::App("$family!App", $Argument))"

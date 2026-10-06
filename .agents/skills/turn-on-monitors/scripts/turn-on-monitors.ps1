$ErrorActionPreference = 'Stop'

if ([Environment]::OSVersion.Platform -ne [PlatformID]::Win32NT) {
    throw 'This script requires an interactive Windows desktop session.'
}

if (-not ('CodexMonitorPower.NativeMethods' -as [type])) {
    Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;

namespace CodexMonitorPower
{
    public static class NativeMethods
    {
        [DllImport("user32.dll", EntryPoint = "SendMessageTimeoutW", SetLastError = true)]
        public static extern IntPtr SendMessageTimeout(
            IntPtr hWnd, uint message, UIntPtr wParam, IntPtr lParam,
            uint flags, uint timeout, out UIntPtr result);
    }
}
'@
}

# HWND_BROADCAST, WM_SYSCOMMAND, SC_MONITORPOWER, display on (-1).
$messageResult = [UIntPtr]::Zero
$sent = [CodexMonitorPower.NativeMethods]::SendMessageTimeout(
    [IntPtr]0xffff, [uint32]0x0112, [UIntPtr]0xf170, [IntPtr](-1),
    [uint32]0x0002, [uint32]1000, [ref]$messageResult)

if ($sent -eq [IntPtr]::Zero) {
    $nativeError = [Runtime.InteropServices.Marshal]::GetLastWin32Error()
    throw "Display-on request failed or timed out (Win32 error: $nativeError)."
}

Write-Output 'Display-on request sent. Running tasks and system power policies were not changed.'

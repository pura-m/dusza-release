"""Windows EXE GUI-indítás és szabályos bezárás elkülönített, nem látható asztalon.

Win32 API-t használ, nem avatkozik a felhasználó aktív asztalába.
"""
import ctypes as c
import argparse
from ctypes import wintypes as w
from pathlib import Path
import subprocess
import time
import uuid

ROOT = Path(__file__).resolve().parents[1]


class StartupInfo(c.Structure):
    _fields_ = [('cb', w.DWORD), ('lpReserved', w.LPWSTR), ('lpDesktop', w.LPWSTR), ('lpTitle', w.LPWSTR), ('dwX', w.DWORD), ('dwY', w.DWORD), ('dwXSize', w.DWORD), ('dwYSize', w.DWORD), ('dwXCountChars', w.DWORD), ('dwYCountChars', w.DWORD), ('dwFillAttribute', w.DWORD), ('dwFlags', w.DWORD), ('wShowWindow', w.WORD), ('cbReserved2', w.WORD), ('lpReserved2', c.POINTER(c.c_byte)), ('hStdInput', w.HANDLE), ('hStdOutput', w.HANDLE), ('hStdError', w.HANDLE)]


class ProcessInfo(c.Structure):
    _fields_ = [('hProcess', w.HANDLE), ('hThread', w.HANDLE), ('dwProcessId', w.DWORD), ('dwThreadId', w.DWORD)]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pickaxe-editor', action='store_true')
    args = parser.parse_args()
    user = c.WinDLL('user32', use_last_error=True)
    kernel = c.WinDLL('kernel32', use_last_error=True)
    callback_type = c.WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM)
    user.CreateDesktopW.argtypes = [w.LPCWSTR, w.LPCWSTR, c.c_void_p, w.DWORD, w.DWORD, c.c_void_p]
    user.CreateDesktopW.restype = w.HANDLE
    user.EnumDesktopWindows.argtypes = [w.HANDLE, callback_type, w.LPARAM]
    user.GetWindowTextW.argtypes = [w.HWND, w.LPWSTR, c.c_int]
    user.PostMessageW.argtypes = [w.HWND, w.UINT, w.WPARAM, w.LPARAM]
    user.CloseDesktop.argtypes = [w.HANDLE]
    kernel.CreateProcessW.argtypes = [w.LPCWSTR, w.LPWSTR, c.c_void_p, c.c_void_p, w.BOOL, w.DWORD, c.c_void_p, w.LPCWSTR, c.POINTER(StartupInfo), c.POINTER(ProcessInfo)]
    kernel.WaitForSingleObject.argtypes = [w.HANDLE, w.DWORD]
    kernel.GetExitCodeProcess.argtypes = [w.HANDLE, c.POINTER(w.DWORD)]
    kernel.CloseHandle.argtypes = [w.HANDLE]
    name = 'MineScriptCheck' + uuid.uuid4().hex
    desktop = user.CreateDesktopW(name, None, None, 0, 0x10000000, None)
    if not desktop:
        raise c.WinError(c.get_last_error())
    process = ProcessInfo()
    found: list[int] = []
    editors: set[int] = set()
    startup = StartupInfo()
    startup.cb = c.sizeof(startup)
    startup.lpDesktop = name
    startup.dwFlags = 1
    startup.wShowWindow = 0
    arguments = [str(ROOT / 'dist/robot.exe'), str(ROOT / 'examples/input_video.txt'), str(ROOT / '.work/gui_smoke_output.txt')]
    if args.pickaxe_editor:
        arguments.append('--pickaxe-editor')
    command = c.create_unicode_buffer(subprocess.list2cmdline(arguments))

    @callback_type
    def inspect(hwnd, _param):
        title = c.create_unicode_buffer(512)
        user.GetWindowTextW(hwnd, title, len(title))
        if title.value.endswith(' — MineScript'):
            found.append(hwnd)
        if title.value == 'MineScript — csákánybeállító':
            editors.add(hwnd)
        return True

    try:
        if not kernel.CreateProcessW(None, command, None, None, False, 0x08000000, None, str(ROOT), c.byref(startup), c.byref(process)):
            raise c.WinError(c.get_last_error())
        deadline = time.monotonic() + 45
        while time.monotonic() < deadline:
            user.EnumDesktopWindows(desktop, inspect, 0)
            if found and (not args.pickaxe_editor or editors):
                break
            if kernel.WaitForSingleObject(process.hProcess, 100) == 0:
                raise AssertionError('Az EXE ablaka nem jött létre; a folyamat már kilépett.')
        assert found, 'A MineScript főablak nem jelent meg 45 másodpercen belül.'
        assert not args.pickaxe_editor or editors, 'A csákánybeállító nem nyílt meg.'
        # WM_CLOSE: a Qt saját closeEvent ága és eseményhurka fejezi be a futást.
        user.PostMessageW(found[0], 0x0010, 0, 0)
        assert kernel.WaitForSingleObject(process.hProcess, 10000) == 0, 'A GUI nem záródott be szabályosan.'
        code = w.DWORD()
        kernel.GetExitCodeProcess(process.hProcess, c.byref(code))
        assert code.value == 0, f'Hibás kilépési kód: {code.value}'
        print('A Windows EXE valódi Qt-főablaka létrejött, és szabályosan, 0 kóddal bezárult.')
        if args.pickaxe_editor:
            print('A --pickaxe-editor kapcsoló a csákánybeállítót is megnyitotta.')
    finally:
        if process.hProcess:
            if kernel.WaitForSingleObject(process.hProcess, 0) != 0:
                subprocess.run(['taskkill', '/PID', str(process.dwProcessId), '/T', '/F'], capture_output=True)
            kernel.CloseHandle(process.hThread)
            kernel.CloseHandle(process.hProcess)
        user.CloseDesktop(desktop)


if __name__ == '__main__':
    main()

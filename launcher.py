# -*- coding: utf-8 -*-
"""
Industrial Economic Growth Calculator - Standalone Launcher
This launcher works both in development and PyInstaller frozen mode
"""
import subprocess
import sys
import os
import socket
import time
import threading
import webbrowser

STREAMLIT_PORT = 8501

def find_free_port(start_port=8501):
    port = start_port
    while True:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(('localhost', port)) != 0:
                return port
            port += 1

def get_resource_path():
    """Get base path for resources - works in both dev and frozen mode"""
    if getattr(sys, 'frozen', False):
        return sys._MEIPASS
    else:
        return os.path.dirname(os.path.abspath(__file__))

def get_app_path():
    return os.path.join(get_resource_path(), 'app.py')

def get_python_executable():
    """Get Python executable - in frozen mode, use the bundled Python"""
    if getattr(sys, 'frozen', False):
        # In frozen mode with directory build, Python should be in the same folder
        exe_dir = os.path.dirname(sys.executable)
        # Try python.exe first (in _internal folder or same folder)
        possible_paths = [
            os.path.join(exe_dir, 'python.exe'),
            os.path.join(exe_dir, '_internal', 'python.exe'),
            os.path.join(os.path.dirname(exe_dir), 'python.exe'),  # parent dir
        ]
        
        # Also check if we're in a COLLECT directory structure
        base_dir = os.path.dirname(exe_dir) if exe_dir.endswith('_internal') else exe_dir
        possible_paths.extend([
            os.path.join(base_dir, 'python.exe'),
            os.path.join(sys._MEIPASS, 'python.exe'),
        ])
        
        for path in possible_paths:
            if os.path.exists(path):
                return path
        
        # If no python.exe found, try pythonw.exe
        for path in [p.replace('python.exe', 'pythonw.exe') for p in possible_paths]:
            if os.path.exists(path):
                return path
        
        print(f"Warning: Could not find bundled Python, trying system Python")
        print(f"Searched paths: {possible_paths}")
        return 'python'  # Fallback to system Python
    else:
        return sys.executable

def check_streamlit(python_exe):
    """Check if streamlit is available in the target Python"""
    try:
        result = subprocess.run([python_exe, '-m', 'streamlit', '--version'], 
                               capture_output=True, text=True, timeout=5)
        return result.returncode == 0
    except:
        return False

def start_streamlit():
    port = find_free_port(STREAMLIT_PORT)
    app_path = get_app_path()
    python_exe = get_python_executable()
    
    if not os.path.exists(app_path):
        raise FileNotFoundError(f"Cannot find app file: {app_path}")
    
    print(f"Using Python: {python_exe}")
    
    # Check streamlit availability
    if not check_streamlit(python_exe):
        # Try finding python in other locations
        print("Streamlit not found, checking alternative Python locations...")
        for alt_path in ['python', 'python3', 'py']:
            if check_streamlit(alt_path):
                python_exe = alt_path
                print(f"Found working Python: {python_exe}")
                break
        else:
            raise RuntimeError(
                "Streamlit module not found!\n"
                "If this is a standalone build, please check the distribution files.\n"
                "If running from source, install with: pip install streamlit pandas xlsxwriter openpyxl"
            )
    
    cmd = [
        python_exe, '-m', 'streamlit', 'run', app_path,
        '--server.port', str(port),
        '--server.headless', 'true',
        '--browser.serverAddress', 'localhost',
        '--browser.gatherUsageStats', 'false',
        '--server.enableCORS', 'false',
        '--server.enableXsrfProtection', 'false'
    ]
    
    print(f"Command: {' '.join(cmd)}")
    print(f"App: {app_path}")
    
    # Set up environment for the subprocess
    env = os.environ.copy()
    # Add the resource path to PYTHONPATH to help find modules
    resource_path = get_resource_path()
    if 'PYTHONPATH' in env:
        env['PYTHONPATH'] = f"{resource_path}{os.pathsep}{env['PYTHONPATH']}"
    else:
        env['PYTHONPATH'] = resource_path
    
    process = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding='utf-8',
        errors='ignore',
        env=env
    )
    
    return process, port

def wait_for_server(port, timeout=30):
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(1)
                s.connect(('localhost', port))
                return True
        except:
            time.sleep(0.5)
    return False

def open_browser(url):
    time.sleep(2)
    webbrowser.open(url)

def show_error(message):
    import tkinter as tk
    from tkinter import messagebox
    root = tk.Tk()
    root.withdraw()
    messagebox.showerror("Error", message)
    root.destroy()

def main():
    print("=" * 50)
    print("Industrial Economic Growth Calculator")
    print("=" * 50)
    print()
    
    print(f"Frozen mode: {getattr(sys, 'frozen', False)}")
    print(f"Executable: {sys.executable}")
    print(f"Resource path: {get_resource_path()}")
    print()
    
    try:
        print("Starting service...")
        process, port = start_streamlit()
        print(f"Process started (PID: {process.pid})")
        print(f"Waiting for server (port: {port})...")
        
        if not wait_for_server(port, timeout=30):
            # Read any error output
            try:
                stdout, _ = process.communicate(timeout=2)
                if stdout:
                    print("Server output:")
                    print(stdout[-2000:] if len(stdout) > 2000 else stdout)
            except:
                pass
            print("Server timeout!")
            process.terminate()
            input("Press Enter to exit...")
            return
        
        print("OK - Server ready")
        print()
        
        url = f"http://localhost:{port}"
        print(f"Opening browser: {url}")
        browser_thread = threading.Thread(target=open_browser, args=(url,))
        browser_thread.daemon = True
        browser_thread.start()
        
        print()
        print("=" * 50)
        print("App is running in your browser!")
        print(f"URL: {url}")
        print("=" * 50)
        print()
        print("Press Ctrl+C or close this window to stop")
        print()
        
        # Show output
        while True:
            line = process.stdout.readline()
            if not line:
                break
            print(line.strip())
        
        process.wait()
        
    except KeyboardInterrupt:
        print("\nStopping service...")
        try:
            process.terminate()
            process.wait(timeout=5)
        except:
            try:
                process.kill()
            except:
                pass
        print("Service stopped")
        
    except Exception as e:
        error_msg = str(e)
        print(f"Error: {error_msg}")
        import traceback
        traceback.print_exc()
        show_error(f"{error_msg}\n\nSee console for details.")
        input("Press Enter to exit...")

if __name__ == "__main__":
    main()

import platform
import subprocess
import re
import shutil

def _run(cmd):
    # Run command and return stdout (text) or raise subprocess.CalledProcessError.
    return subprocess.check_output(cmd, stderr=subprocess.STDOUT, text=True)

def get_ssid():
    system = platform.system()

    # ---------- Windows ----------
    if system == "Windows":
        try:
            out = _run(["netsh", "wlan", "show", "interfaces"])
            # Look for a line like: "    SSID                   : MyNetwork"
            m = re.search(r'^\s*SSID\s*:\s*(.+)\r?$', out, flags=re.MULTILINE)
            if m:
                ssid = m.group(1).strip()
                # Sometimes output contains "SSID                   : <hidden>" or similar – handle that if needed
                return ssid or None
        except subprocess.CalledProcessError:
            return None

    # ---------- macOS ----------
    if system == "Darwin":
        # Try networksetup first (more portable)
        airport_if = None
        try:
            # networksetup returns: "Current Wi-Fi Network: SSID_NAME"
            out = _run(["/usr/sbin/networksetup", "-getairportnetwork", "en0"])
            m = re.search(r"Current Wi-Fi Network:\s*(.+)$", out)
            if m:
                return m.group(1).strip()
        except subprocess.CalledProcessError:
            # maybe the Wi-Fi interface is en1; try a more general airport tool if available
            pass

        # try the "airport" tool if present (macOS has it but path may vary)
        airport_path = "/System/Library/PrivateFrameworks/Apple80211.framework/Versions/Current/Resources/airport"
        if shutil.which(airport_path) or shutil.which("airport"):
            try:
                path = airport_path if shutil.which(airport_path) else "airport"
                out = _run([path, "-I"])
                # Look for: "    SSID: MyNetwork"
                m = re.search(r'^\s*SSID:\s*(.+)\r?$', out, flags=re.MULTILINE)
                if m:
                    return m.group(1).strip()
            except subprocess.CalledProcessError:
                return None

    # ---------- Linux ----------
    if system == "Linux":
        # Try iwgetid -r (simplest)
        if shutil.which("iwgetid"):
            try:
                out = _run(["iwgetid", "-r"]).strip()
                return out or None
            except subprocess.CalledProcessError:
                pass

        # Try nmcli (NetworkManager)
        if shutil.which("nmcli"):
            try:
                # -t terse, -f active,ssid dev wifi => lines like "yes:MYSSID"
                out = _run(["nmcli", "-t", "-f", "active,ssid", "dev", "wifi"])
                for line in out.splitlines():
                    if line.startswith("yes:"):
                        ssid = line.split(":", 1)[1]
                        return ssid or None
            except subprocess.CalledProcessError:
                pass

        # As a fallback, try parsing iwconfig (older tool)
        if shutil.which("iwconfig"):
            try:
                out = _run(["iwconfig"])
                # Search for ESSID:"MyNetwork"
                m = re.search(r'ESSID:"([^"]+)"', out)
                if m:
                    return m.group(1)
            except subprocess.CalledProcessError:
                pass

    # Unknown OS or no tool found / not connected
    return None

# Example usage:
if __name__ == "__main__":
    ssid = get_ssid()
    if ssid:
        print("Connected to SSID:", ssid)
    else:
        print("No Wi‑Fi SSID found (not connected or tool missing).")

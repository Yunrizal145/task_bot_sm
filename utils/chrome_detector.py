"""
Chrome Instance Detector
Detect running Chrome instances with remote debugging enabled
"""
import subprocess
import re
import requests
from typing import List, Dict, Optional


def detect_chrome_instances() -> List[Dict]:
    """
    Detect all running Chrome instances with CDP enabled
    
    Returns:
        List of dicts with keys: port, url, version, profile
    """
    instances = []
    
    # Common CDP ports to check
    common_ports = [9222, 9223, 9224, 9225, 9226, 9227, 9228, 9229]
    
    for port in common_ports:
        cdp_url = f"http://localhost:{port}"
        
        try:
            # Try to fetch version info from CDP
            response = requests.get(f"{cdp_url}/json/version", timeout=1)
            
            if response.status_code == 200:
                data = response.json()
                
                # Extract user agent to get profile info
                user_agent = data.get("User-Agent", "")
                browser_version = data.get("Browser", "Chrome")
                
                # Try to extract profile from user data dir (if available)
                profile_name = extract_profile_from_user_agent(user_agent)
                
                instances.append({
                    "port": port,
                    "url": cdp_url,
                    "version": browser_version,
                    "profile": profile_name or "Unknown Profile",
                    "user_agent": user_agent,
                    "websocket": data.get("webSocketDebuggerUrl", "")
                })
                
        except (requests.RequestException, ValueError):
            # Port not listening or not a CDP endpoint
            continue
    
    return instances


def extract_profile_from_user_agent(user_agent: str) -> Optional[str]:
    """
    Try to extract profile name from user agent or other metadata
    
    Returns:
        Profile name or None
    """
    # This is a placeholder - Chrome doesn't expose profile name via CDP
    # We can only guess based on port convention or other heuristics
    return None


def get_chrome_processes() -> List[Dict]:
    """
    Get Chrome processes with command line arguments (Windows only)
    
    Returns:
        List of dicts with keys: pid, port, user_data_dir, profile_directory
    """
    processes = []
    
    try:
        # Windows: use wmic to get command line
        cmd = 'wmic process where "name=\'chrome.exe\'" get ProcessId,CommandLine /format:list'
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=5)
        
        if result.returncode == 0:
            output = result.stdout
            
            # Parse output
            current_process = {}
            for line in output.split('\n'):
                line = line.strip()
                
                if not line:
                    if current_process:
                        processes.append(current_process)
                        current_process = {}
                    continue
                
                if '=' in line:
                    key, value = line.split('=', 1)
                    key = key.strip()
                    value = value.strip()
                    
                    if key == "CommandLine":
                        # Extract port
                        port_match = re.search(r'--remote-debugging-port=(\d+)', value)
                        if port_match:
                            current_process['port'] = int(port_match.group(1))
                        
                        # Extract user data dir
                        udd_match = re.search(r'--user-data-dir=([^\s]+)', value)
                        if udd_match:
                            current_process['user_data_dir'] = udd_match.group(1).strip('"')
                        
                        # Extract profile directory
                        profile_match = re.search(r'--profile-directory=([^\s]+)', value)
                        if profile_match:
                            current_process['profile_directory'] = profile_match.group(1).strip('"')
                    
                    elif key == "ProcessId":
                        current_process['pid'] = value
            
            # Don't forget last process
            if current_process:
                processes.append(current_process)
    
    except (subprocess.SubprocessError, subprocess.TimeoutExpired):
        pass
    
    return processes


def get_enhanced_chrome_instances() -> List[Dict]:
    """
    Get Chrome instances with both CDP info and process info
    
    Returns:
        List of dicts combining CDP data and process data
    """
    cdp_instances = detect_chrome_instances()
    process_instances = get_chrome_processes()
    
    # Merge data by port
    enhanced = []
    
    for cdp in cdp_instances:
        port = cdp['port']
        
        # Find matching process
        matching_process = None
        for proc in process_instances:
            if proc.get('port') == port:
                matching_process = proc
                break
        
        enhanced_instance = {
            **cdp,
            'pid': matching_process.get('pid') if matching_process else None,
            'user_data_dir': matching_process.get('user_data_dir') if matching_process else None,
            'profile_directory': matching_process.get('profile_directory') if matching_process else None
        }
        
        enhanced.append(enhanced_instance)
    
    return enhanced


def format_chrome_instance_display(instance: Dict) -> str:
    """
    Format Chrome instance for menu display
    
    Args:
        instance: Dict with port, version, profile, etc.
    
    Returns:
        Formatted string for display
    """
    port = instance['port']
    version = instance.get('version', 'Chrome')
    profile_dir = instance.get('profile_directory', 'Unknown')
    user_data = instance.get('user_data_dir', '')
    
    # Shorten user data dir for display
    if user_data:
        if '\\' in user_data:
            parts = user_data.split('\\')
            if len(parts) > 3:
                user_data = '...\\' + '\\'.join(parts[-2:])
    
    display = f"Port {port}"
    
    if profile_dir and profile_dir != 'Unknown':
        display += f" - Profile: {profile_dir}"
    elif user_data:
        display += f" - {user_data}"
    
    # Add version
    if version != 'Chrome':
        display += f" ({version})"
    
    return display


if __name__ == "__main__":
    """Test detection"""
    print("=== Chrome Instance Detector ===\n")
    
    print("Detecting Chrome instances with CDP enabled...\n")
    instances = get_enhanced_chrome_instances()
    
    if not instances:
        print("❌ No Chrome instances found with remote debugging enabled")
        print("\nTo enable remote debugging, launch Chrome with:")
        print("  chrome.exe --remote-debugging-port=9223 --user-data-dir=C:\\chrome-debug")
    else:
        print(f"✓ Found {len(instances)} Chrome instance(s):\n")
        
        for i, inst in enumerate(instances, 1):
            print(f"{i}. {format_chrome_instance_display(inst)}")
            print(f"   URL: {inst['url']}")
            if inst.get('pid'):
                print(f"   PID: {inst['pid']}")
            print()

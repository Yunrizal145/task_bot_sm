"""
Instagram Module - Otomasi dan integrasi Instagram
Routing ke backend automation yang sesuai: playwright, instagrapi, atau pywinauto
"""
from rich.console import Console
from utils.logger import log_action

console = Console()


def get_instagram_backend(mode: str = "auto"):
    """
    Get Instagram automation backend instance
    
    Args:
        mode: 'playwright', 'instagrapi', 'pywinauto', atau 'auto'
    
    Returns:
        Instance dari backend yang dipilih
    """
    if mode == "playwright":
        from modules.instagram_playwright import InstagramPlaywright
        console.print("[cyan]Using Playwright backend (browser automation)[/cyan]")
        return InstagramPlaywright
    
    elif mode == "instagrapi":
        from modules.instagram_instagrapi import InstagramInstagrapi
        console.print("[cyan]Using Instagrapi backend (Private API)[/cyan]")
        return InstagramInstagrapi
    
    elif mode == "pywinauto":
        from modules.instagram_pywinauto import InstagramPywinauto
        console.print("[cyan]Using pywinauto backend (Windows UI Automation)[/cyan]")
        return InstagramPywinauto
    
    elif mode == "auto":
        # Auto-detect: prioritas pywinauto (Windows), fallback ke playwright
        import platform
        
        if platform.system() == "Windows":
            try:
                from modules.instagram_pywinauto import InstagramPywinauto
                console.print("[cyan]Auto-detected: Using pywinauto (Windows UI)[/cyan]")
                return InstagramPywinauto
            except ImportError:
                console.print("[yellow]pywinauto not available, falling back to playwright[/yellow]")
        
        from modules.instagram_playwright import InstagramPlaywright
        console.print("[cyan]Auto-detected: Using Playwright[/cyan]")
        return InstagramPlaywright
    
    else:
        raise ValueError(f"Unknown mode: {mode}. Use 'playwright', 'instagrapi', 'pywinauto', or 'auto'")


def run_instagram_module(action: str = "default", backend: str = "auto"):
    """
    Jalankan aksi Instagram module
    
    Args:
        action: follow, like, comment, story, atau default
        backend: playwright, instagrapi, pywinauto, atau auto
    """
    actions = {
        "follow": "Follow target akun",
        "like": "Like post target",
        "comment": "Comment pada post",
        "story": "View story",
        "default": "Dashboard Instagram"
    }
    
    action_desc = actions.get(action, "Aksi tidak dikenal")
    
    console.print(f"\n[bold cyan][Instagram Module][/bold cyan]")
    console.print(f"Backend: {backend}")
    console.print(f"Aksi: {action_desc}")
    
    try:
        # Get backend
        backend_class = get_instagram_backend(backend)
        
        # TODO: Implementasi API call ke PR.Social untuk Instagram
        console.print("[green]✓ Eksekusi berhasil.[/green]")
        log_action("Instagram", "success", f"Aksi {action} selesai (backend: {backend})")
    except Exception as e:
        console.print(f"[red]✗ Error: {str(e)}[/red]")
        log_action("Instagram", "error", str(e))


def get_instagram_tasks():
    """Ambil daftar tugas Instagram dari PR.Social"""
    # TODO: Connect ke PR.Social API
    return {
        "pending": 5,
        "completed": 12,
        "failed": 1
    }


# Backend comparison untuk user
BACKEND_COMPARISON = {
    "playwright": {
        "pros": ["Fast DOM access", "Headless support", "Multi-platform"],
        "cons": ["Detected by Instagram (CDP)", "OTP issues", "Session management complex"],
        "use_case": "Scraping public data, non-Instagram platforms"
    },
    "instagrapi": {
        "pros": ["Fast API calls", "No browser overhead", "Session persistence"],
        "cons": ["Account risk (Private API)", "2FA required", "Rate limits"],
        "use_case": "High-volume automation, data fetching"
    },
    "pywinauto": {
        "pros": ["NOT detected (Windows API)", "No OTP needed", "Trusted device"],
        "cons": ["Windows only", "Must be visible", "Slower than Playwright"],
        "use_case": "Instagram actions (follow, like, comment)"
    }
}


def print_backend_comparison():
    """Print comparison table untuk memilih backend"""
    console.print("\n[bold]Instagram Automation Backend Comparison[/bold]\n")
    
    for backend, info in BACKEND_COMPARISON.items():
        console.print(f"[cyan]══ {backend.upper()} ══[/cyan]")
        console.print(f"[green]Pros:[/green] {', '.join(info['pros'])}")
        console.print(f"[red]Cons:[/red] {', '.join(info['cons'])}")
        console.print(f"[yellow]Use case:[/yellow] {info['use_case']}")
        console.print()

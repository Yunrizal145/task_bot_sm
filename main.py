#!/usr/bin/env python3
"""
Task Bot SM (Social Media)
Multi-platform CLI untuk manajemen tugas sosial media

Author: Hammad Yunrizal Aushaf
GitHub: @Yunrizal145
"""
import sys
from prompt_toolkit import PromptSession
from prompt_toolkit.completion import WordCompleter
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from utils.license_check import verify_license, activate_license, get_machine_id, get_license_info
from modules.instagram import run_instagram_module, get_instagram_tasks
from modules.tiktok import run_tiktok_module, get_tiktok_tasks
from modules.github_mod import run_github_module, get_github_tasks
from modules.twitter import run_twitter_module, get_twitter_tasks
from utils.logger import log_action
from utils.api_client import get_api_client

console = Console()


def print_banner():
    """Display aplikasi banner"""
    banner = """
[bold cyan]╔═══════════════════════════════════════════════════════╗[/bold cyan]
[bold cyan]║[/bold cyan]      [bold white]TASK BOT SM - Social Media Manager[/bold white]      [bold cyan]║[/bold cyan]
[bold cyan]║[/bold cyan]           [dim]Multi-Platform CLI v1.0[/dim]              [bold cyan]║[/bold cyan]
[bold cyan]╚═══════════════════════════════════════════════════════╝[/bold cyan]

[dim]Built with Python 3.13 | Rich | Prompt Toolkit[/dim]
[dim]Author: Hammad Yunrizal Aushaf (@Yunrizal145)[/dim]
"""
    console.print(banner)


def check_license():
    """License validation saat startup"""
    is_valid, msg = verify_license()
    
    if not is_valid:
        console.print(f"\n[yellow]⚠ Status Lisensi: {msg}[/yellow]")
        machine_id = get_machine_id()
        console.print(f"[dim]Machine ID: [bold]{machine_id}[/bold][/dim]\n")
        
        key = console.input("[cyan]Masukkan License Key[/cyan] (atau ketik '[bold]demo[/bold]' untuk uji coba): ").strip()
        
        if key:
            success, message = activate_license(key)
            if success:
                console.print(f"[green]✓ {message}[/green]\n")
                log_action("License", "success", f"Activated with key: {key}")
                return True
            else:
                console.print(f"[red]✗ {message}[/red]")
                log_action("License", "error", f"Failed activation: {message}")
                return False
        else:
            console.print("[red]Lisensi diperlukan untuk menjalankan aplikasi.[/red]")
            return False
    else:
        console.print(f"[green]✓ {msg}[/green]\n")
        return True


def show_help():
    """Tampilkan tabel help"""
    table = Table(title="[bold cyan]Daftar Perintah Task Bot SM[/bold cyan]", show_header=True, header_style="bold magenta")
    table.add_column("Perintah", style="cyan", width=20)
    table.add_column("Deskripsi", style="white")
    
    table.add_row("help", "Menampilkan daftar perintah ini")
    table.add_row("setup-api", "Setup PR.Social API Key")
    table.add_row("info", "Menampilkan informasi akun (real data dari PR.Social)")
    table.add_row("tugas", "Ringkasan tugas dari PR.Social")
    table.add_row("wallet", "Saldo & riwayat wallet dari PR.Social")
    table.add_row("license", "Melihat status aktivasi lisensi perangkat")
    table.add_row("", "")
    table.add_row("ig [aksi]", "Instagram: follow, like, comment, story")
    table.add_row("tiktok [aksi]", "TikTok: follow, like, comment, share")
    table.add_row("github [aksi]", "GitHub: star, follow, fork, watch")
    table.add_row("twitter [aksi]", "Twitter/X: follow, like, retweet, comment")
    table.add_row("", "")
    table.add_row("clear", "Bersihkan layar terminal")
    table.add_row("exit / quit", "Keluar dari aplikasi")
    
    console.print(table)


def setup_api_key():
    """Setup PR.Social Worker API Key"""
    api_client = get_api_client()
    
    console.print("\n[bold cyan]🔑 Setup PR.Social Worker API Key[/bold cyan]")
    console.print("[dim]Dapatkan API Key dari https://pr.social/worker → API Keys[/dim]")
    console.print("[dim]Format: prsa_xxxxxxxxxxxxxxxxxxxx[/dim]\n")
    
    api_key = console.input("[cyan]Masukkan PR.Social API Key:[/cyan] ").strip()
    
    if not api_key:
        console.print("[red][ERR] API Key tidak boleh kosong![/red]\n")
        return
    
    if not api_key.startswith('prsa_'):
        console.print("[red][ERR] Invalid API key format. Harus dimulai dengan 'prsa_'[/red]\n")
        log_action("API Setup", "error", "Invalid API key format")
        return
    
    if api_client.save_config(api_key):
        console.print("[green][OK] API Key berhasil disimpan![/green]")
        log_action("API Setup", "success", "API Key configured")
        
        # Test koneksi dengan health check
        console.print("\n[dim]Menguji koneksi ke PR.Social...[/dim]")
        health = api_client.health_check()
        
        if health.get('success'):
            console.print("[green][OK] API Connected! Health check passed.[/green]")
            log_action("API Test", "success", "Connection successful")
            
            # Validasi API key dengan get services
            console.print("[dim]Memvalidasi API key...[/dim]")
            services_result = api_client.get_services()
            
            if services_result.get('success'):
                services_count = len(services_result.get('data', {}).get('response', []))
                console.print(f"[green][OK] API Key valid! {services_count} services tersedia.[/green]\n")
                log_action("API Validation", "success", f"{services_count} services found")
            else:
                error = services_result.get('error', 'Unknown error')
                console.print(f"[yellow][WARN] API Key tersimpan tapi validasi gagal: {error}[/yellow]")
                console.print("[dim]Cek apakah API key Anda memiliki permission yang benar.[/dim]\n")
                log_action("API Validation", "warning", error)
        else:
            console.print(f"[yellow][WARN] API Key tersimpan tapi koneksi gagal: {health.get('error')}[/yellow]")
            console.print("[dim]Pastikan Anda terhubung ke internet.[/dim]\n")
            log_action("API Test", "warning", str(health.get('error')))
    else:
        console.print("[red][ERR] Gagal menyimpan API Key[/red]\n")
        log_action("API Setup", "error", "Failed to save API Key")


def show_info():
    """Tampilkan info bot operator dari PR.Social API"""
    api_client = get_api_client()
    
    console.print("\n[bold]📊 Informasi Bot Operator:[/bold]")
    
    if not api_client.is_authenticated():
        console.print("[yellow][WARN] API Key belum disetup. Gunakan 'setup-api' terlebih dahulu.[/yellow]\n")
        return
    
    console.print("[dim]Mengambil data dari PR.Social...[/dim]")
    
    # Test koneksi terlebih dahulu
    health = api_client.health_check()
    if not health.get('success'):
        console.print(f"[red][ERR] Tidak bisa terhubung ke API: {health.get('error')}[/red]\n")
        log_action("API Health", "error", "Connection failed")
        return
    
    console.print("[green][OK] API Connected[/green]")
    
    # Get statistics
    stats_result = api_client.get_statistics()
    
    if stats_result.get('success'):
        stats = stats_result.get('data', {})
        
        console.print("\n[bold]Available Orders per Platform:[/bold]")
        total = stats.get('total_available', 0)
        console.print(f"Instagram:  [cyan]{stats.get('instagram', {}).get('available', 0)}[/cyan] orders ({stats.get('instagram', {}).get('services', 0)} services)")
        console.print(f"TikTok:     [cyan]{stats.get('tiktok', {}).get('available', 0)}[/cyan] orders ({stats.get('tiktok', {}).get('services', 0)} services)")
        console.print(f"YouTube:    [cyan]{stats.get('youtube', {}).get('available', 0)}[/cyan] orders ({stats.get('youtube', {}).get('services', 0)} services)")
        console.print(f"Twitter:    [cyan]{stats.get('twitter', {}).get('available', 0)}[/cyan] orders ({stats.get('twitter', {}).get('services', 0)} services)")
        console.print(f"Telegram:   [cyan]{stats.get('telegram', {}).get('available', 0)}[/cyan] orders ({stats.get('telegram', {}).get('services', 0)} services)")
        console.print(f"\n[bold green]Total Available Orders: {total}[/bold green]\n")
        
        log_action("Bot Info", "success", f"Bot operator stats fetched: {total} total orders")
    else:
        console.print(f"[red][ERR] Gagal mengambil data: {stats_result.get('error', 'Unknown error')}[/red]\n")
        log_action("Bot Info", "error", str(stats_result.get('error')))


def show_tasks():
    """Tampilkan services/orders yang tersedia dari PR.Social API"""
    api_client = get_api_client()
    
    console.print("\n[bold cyan]📋 Available Services & Orders[/bold cyan]\n")
    
    if not api_client.is_authenticated():
        console.print("[yellow][WARN] API Key belum disetup. Gunakan 'setup-api' terlebih dahulu.[/yellow]")
        console.print("[dim]Menampilkan data dummy...[/dim]\n")
        
        # Fallback ke dummy data
        ig_tasks = get_instagram_tasks()
        tt_tasks = get_tiktok_tasks()
        gh_tasks = get_github_tasks()
        tw_tasks = get_twitter_tasks()
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("Platform", style="cyan", width=15)
        table.add_column("Pending", justify="center", style="yellow")
        table.add_column("Completed", justify="center", style="green")
        table.add_column("Failed", justify="center", style="red")
        
        table.add_row("Instagram", str(ig_tasks.get('pending', 0)), str(ig_tasks.get('completed', 0)), str(ig_tasks.get('failed', 0)))
        table.add_row("TikTok", str(tt_tasks.get('pending', 0)), str(tt_tasks.get('completed', 0)), str(tt_tasks.get('failed', 0)))
        table.add_row("GitHub", str(gh_tasks.get('pending', 0)), str(gh_tasks.get('completed', 0)), str(gh_tasks.get('failed', 0)))
        table.add_row("Twitter/X", str(tw_tasks.get('pending', 0)), str(tw_tasks.get('completed', 0)), str(tw_tasks.get('failed', 0)))
        
        console.print(table)
        console.print()
        return
    
    console.print("[dim]Mengambil services dari PR.Social...[/dim]\n")
    
    # Fetch real data dari API
    services_result = api_client.get_services()
    
    if services_result.get('success'):
        services = services_result.get('data', {}).get('response', [])
        
        if not services:
            console.print("[yellow][WARN] Tidak ada services tersedia saat ini.[/yellow]\n")
            log_action("Services", "info", "No services available")
            return
        
        # Group services by platform
        by_platform = {}
        for service in services:
            platform = service.get('platform', 'unknown')
            if platform not in by_platform:
                by_platform[platform] = []
            by_platform[platform].append(service)
        
        # Display by platform
        for platform in sorted(by_platform.keys()):
            platform_services = by_platform[platform]
            total_available = sum(s.get('available', 0) for s in platform_services)
            
            console.print(f"[bold cyan]{platform.upper()}[/bold cyan] - {total_available} orders available ({len(platform_services)} services)")
            
            table = Table(show_header=True, header_style="bold cyan", title=f"{platform}", title_style="bold cyan")
            table.add_column("Service ID", style="yellow", width=10)
            table.add_column("Name", style="white", width=25)
            table.add_column("Action", style="cyan", width=12)
            table.add_column("Available", justify="center", style="green", width=10)
            table.add_column("Reward", style="bold green", width=10)
            
            for svc in platform_services:
                table.add_row(
                    str(svc.get('id', '-')),
                    svc.get('name', 'N/A')[:25],
                    svc.get('action', 'N/A'),
                    str(svc.get('available', 0)),
                    f"${svc.get('reward', 0):.4f}"
                )
            
            console.print(table)
            console.print()
        
        log_action("Services", "success", f"Fetched {len(services)} services")
    else:
        console.print(f"[red][ERR] Gagal mengambil services: {services_result.get('error', 'Unknown error')}[/red]\n")
        log_action("Services", "error", str(services_result.get('error')))


def show_wallet():
    """Tampilkan wallet info dan earnings dari PR.Social"""
    api_client = get_api_client()
    
    console.print("\n[bold]💰 Wallet & Earnings:[/bold]")
    
    if not api_client.is_authenticated():
        console.print("[yellow][WARN] API Key belum disetup. Gunakan 'setup-api' terlebih dahulu.[/yellow]")
        console.print("Saldo: [bold green]0.00 USD[/bold green]")
        console.print("[dim]Earnings: Belum ada transaksi.[/dim]\n")
        return
    
    console.print("[dim]Mengambil info dari PR.Social...[/dim]")
    
    # PR.Social Worker API tidak punya endpoint balance/wallet langsung
    # Wallet info hanya tersedia di dashboard website
    console.print("\n[bold]Wallet Balance:[/bold]")
    console.print("[yellow][INFO] Wallet balance hanya bisa dilihat di:[/yellow]")
    console.print("  → https://pr.social/worker (Developer Area)")
    console.print("  → Dashboard → Balance\n")
    
    console.print("[bold]Earnings Information:[/bold]")
    console.print("[dim]Earnings dikredit INSTANTLY setiap kali report completion diterima.[/dim]")
    console.print("[dim]Withdraw langsung dari website PR.Social.\n[/dim]")
    
    # Get statistics untuk show available earning opportunities
    stats_result = api_client.get_statistics()
    
    if stats_result.get('success'):
        stats = stats_result.get('data', {})
        total = stats.get('total_available', 0)
        
        if total > 0:
            # Calculate potential earnings (average 0.001 per task)
            estimated = total * 0.001
            console.print("[bold]Available Earning Opportunities:[/bold]")
            console.print(f"Total Orders Available: [bold green]{total}[/bold green]")
            console.print(f"Est. Potential Earnings: [bold cyan]~${estimated:.2f}[/bold cyan] (at avg $0.001/task)")
            console.print(f"  (Note: Actual reward varies per service)\n")
        else:
            console.print("[yellow][WARN] Tidak ada orders tersedia saat ini untuk earn.[/yellow]\n")
    else:
        console.print(f"[red][ERR] Gagal mengambil data: {stats_result.get('error', 'Unknown error')}[/red]\n")
    
    log_action("Wallet", "info", "Wallet info displayed")


def show_license_status():
    """Tampilkan status lisensi lengkap"""
    info = get_license_info()
    console.print("\n[bold]🔐 Status Lisensi:[/bold]")
    console.print(f"Valid: {'[green]Ya[/green]' if info['valid'] else '[red]Tidak[/red]'}")
    console.print(f"Message: {info['message']}")
    console.print(f"Machine ID: [bold]{info['machine_id']}[/bold]")
    console.print(f"File Lisensi: {'[green]Ada[/green]' if info['has_license_file'] else '[red]Tidak Ada[/red]'}\n")


def main():
    """Main application loop"""
    print_banner()
    
    # License check
    if not check_license():
        console.print("[red]Aplikasi tidak dapat dijalankan tanpa lisensi valid.[/red]")
        sys.exit(1)
    
    log_action("App", "info", "Task Bot SM dimulai")
    
    # Prompt Toolkit setup
    commands = ['help', 'setup-api', 'info', 'tugas', 'wallet', 'license', 'ig', 'tiktok', 'github', 'twitter', 'clear', 'exit', 'quit']
    completer = WordCompleter(commands, ignore_case=True)
    session = PromptSession(completer=completer)
    
    console.print("[green]✓ Siap digunakan! Ketik 'help' untuk melihat daftar perintah.[/green]\n")
    
    # Main loop
    while True:
        try:
            text = session.prompt("task-bot> ").strip()
        except (KeyboardInterrupt, EOFError):
            console.print("\n[yellow]Keluar...[/yellow]")
            break
        
        if not text:
            continue
        
        parts = text.split()
        cmd = parts[0].lower()
        args = parts[1:] if len(parts) > 1 else []
        
        # Command handling
        if cmd in ['exit', 'quit']:
            console.print("[bold red]Terima kasih telah menggunakan Task Bot SM![/bold red]")
            log_action("App", "info", "Task Bot SM ditutup")
            break
        
        elif cmd == 'help':
            show_help()
        
        elif cmd == 'setup-api':
            setup_api_key()
        
        elif cmd == 'info':
            show_info()
        
        elif cmd == 'tugas':
            show_tasks()
        
        elif cmd == 'wallet':
            show_wallet()
        
        elif cmd == 'license':
            show_license_status()
        
        elif cmd == 'ig':
            action = args[0] if args else "default"
            run_instagram_module(action)
        
        elif cmd == 'tiktok':
            action = args[0] if args else "default"
            run_tiktok_module(action)
        
        elif cmd == 'github':
            action = args[0] if args else "default"
            run_github_module(action)
        
        elif cmd == 'twitter':
            action = args[0] if args else "default"
            run_twitter_module(action)
        
        elif cmd == 'clear':
            console.clear()
            print_banner()
        
        else:
            console.print(f"[red]✗ Perintah tidak dikenal: '{cmd}'. Ketik 'help' untuk bantuan.[/red]")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        console.print(f"\n[bold red]Error fatal: {str(e)}[/bold red]")
        log_action("App", "error", f"Fatal error: {str(e)}")
        sys.exit(1)

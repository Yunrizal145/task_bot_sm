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
from modules.task_executor import get_task_executor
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
    table.add_row("setup-api", "Setup PR.Social Worker API Key")
    table.add_row("info", "Bot operator stats & available orders")
    table.add_row("tugas", "Services & orders yang tersedia per platform")
    table.add_row("wallet", "Wallet info & earning opportunities")
    table.add_row("license", "Melihat status aktivasi lisensi perangkat")
    table.add_row("", "")
    table.add_row("accounts", "[bold]Manage accounts[/bold] (add, check limits, list)")
    table.add_row("run", "[bold]Run task automation[/bold] (fetch & execute orders)")
    table.add_row("", "")
    table.add_row("ig [aksi]", "Instagram module (legacy)")
    table.add_row("tiktok [aksi]", "TikTok module (legacy)")
    table.add_row("github [aksi]", "GitHub module (legacy)")
    table.add_row("twitter [aksi]", "Twitter/X module (legacy)")
    table.add_row("", "")
    table.add_row("clear", "Bersihkan layar terminal")
    table.add_row("exit / quit", "Keluar dari aplikasi")
    
    console.print(table)
    console.print("\n[bold cyan]Workflow:[/bold cyan]")
    console.print("1. [yellow]setup-api[/yellow] → Setup API key")
    console.print("2. [yellow]accounts[/yellow] → Add linked accounts")
    console.print("3. [yellow]run[/yellow] → Run automation\n")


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


def manage_accounts():
    """Manage linked accounts untuk platforms"""
    api_client = get_api_client()
    
    console.print("\n[bold cyan]👥 Manage Accounts[/bold cyan]\n")
    
    if not api_client.is_authenticated():
        console.print("[yellow][WARN] API Key belum disetup. Gunakan 'setup-api' terlebih dahulu.[/yellow]\n")
        return
    
    console.print("[bold]Pilih Action:[/bold]")
    console.print("1. Add accounts (link ke API key)")
    console.print("2. Check account limits")
    console.print("3. List registered accounts (local)")
    console.print("4. Back\n")
    
    choice = console.input("[cyan]Pilih (1-4):[/cyan] ").strip()
    
    if choice == '1':
        # Add accounts
        console.print("\n[bold]Platforms:[/bold] instagram, tiktok, twitter, youtube, telegram")
        platform = console.input("[cyan]Platform:[/cyan] ").strip().lower()
        
        if platform not in ['instagram', 'tiktok', 'twitter', 'youtube', 'telegram']:
            console.print("[red][ERR] Invalid platform.[/red]\n")
            return
        
        usernames_input = console.input("[cyan]Usernames (comma-separated):[/cyan] ").strip()
        usernames = [u.strip() for u in usernames_input.split(',') if u.strip()]
        
        if not usernames:
            console.print("[red][ERR] No usernames provided.[/red]\n")
            return
        
        console.print(f"\n[dim]Linking {len(usernames)} accounts to {platform}...[/dim]")
        result = api_client.add_accounts(platform, usernames)
        
        if result.get('success'):
            data = result.get('data', {})
            added = data.get('added', [])
            already_yours = data.get('already_yours', [])
            
            console.print(f"[green][OK] Added: {len(added)} accounts[/green]")
            if already_yours:
                console.print(f"[yellow][INFO] Already linked: {len(already_yours)} accounts[/yellow]")
            
            # Register to local executor
            executor = get_task_executor(api_client)
            for username in usernames:
                executor.add_account(platform, username)
            
            console.print(f"[green][OK] Accounts registered to local executor.[/green]\n")
            log_action("Manage Accounts", "success", f"Added {len(added)} accounts for {platform}")
        else:
            console.print(f"[red][ERR] Failed: {result.get('error', 'Unknown error')}[/red]\n")
    
    elif choice == '2':
        # Check limits
        console.print("\n[bold]Platforms:[/bold] instagram, tiktok, twitter, youtube, telegram")
        platform = console.input("[cyan]Platform:[/cyan] ").strip().lower()
        usernames_input = console.input("[cyan]Usernames (comma-separated):[/cyan] ").strip()
        usernames = [u.strip() for u in usernames_input.split(',') if u.strip()]
        
        if not usernames:
            console.print("[red][ERR] No usernames provided.[/red]\n")
            return
        
        console.print(f"\n[dim]Checking limits for {len(usernames)} accounts...[/dim]")
        result = api_client.get_account_limits(platform, usernames)
        
        if result.get('success'):
            data = result.get('data', {}).get('response', {})
            
            table = Table(show_header=True, header_style="bold cyan", title="Account Limits")
            table.add_column("Username", style="yellow")
            table.add_column("Ready At", style="white")
            table.add_column("Hour Left", style="green")
            table.add_column("Day Left", style="green")
            
            for username, limits in data.items():
                table.add_row(
                    username,
                    str(limits.get('ready_at', 'Ready')),
                    str(limits.get('hour_left', '-')),
                    str(limits.get('day_left', '-'))
                )
            
            console.print(table)
            console.print()
        else:
            console.print(f"[red][ERR] Failed: {result.get('error', 'Unknown error')}[/red]\n")
    
    elif choice == '3':
        # List local registered accounts
        executor = get_task_executor(api_client)
        console.print("\n[bold]Registered Accounts (Local Executor):[/bold]")
        
        for platform in ['instagram', 'tiktok', 'twitter', 'youtube', 'telegram']:
            accounts = executor.get_registered_accounts(platform)
            if accounts:
                console.print(f"[cyan]{platform.capitalize()}:[/cyan] {', '.join(accounts)}")
        
        console.print()


def run_task_automation():
    """Run automated task execution"""
    api_client = get_api_client()
    
    console.print("\n[bold cyan]🤖 Task Automation[/bold cyan]\n")
    
    if not api_client.is_authenticated():
        console.print("[yellow][WARN] API Key belum disetup. Gunakan 'setup-api' terlebih dahulu.[/yellow]\n")
        return
    
    # Get services
    console.print("[dim]Fetching available services...[/dim]")
    services_result = api_client.get_services()
    
    if not services_result.get('success'):
        console.print(f"[red][ERR] Failed to fetch services: {services_result.get('error')}[/red]\n")
        return
    
    services = services_result.get('data', {}).get('response', [])
    
    if not services:
        console.print("[yellow][WARN] No services available.[/yellow]\n")
        return
    
    # Group by platform
    by_platform = {}
    for svc in services:
        platform = svc.get('platform', 'unknown')
        if platform not in by_platform:
            by_platform[platform] = []
        by_platform[platform].append(svc)
    
    # Display platforms
    console.print("[bold]Available Platforms:[/bold]")
    platforms = sorted(by_platform.keys())
    for idx, platform in enumerate(platforms, 1):
        count = len(by_platform[platform])
        total_orders = sum(s.get('available', 0) for s in by_platform[platform])
        console.print(f"{idx}. {platform.capitalize()} ({count} services, {total_orders} orders)")
    
    console.print(f"{len(platforms) + 1}. Back\n")
    
    choice = console.input(f"[cyan]Pilih platform (1-{len(platforms) + 1}):[/cyan] ").strip()
    
    try:
        choice_idx = int(choice) - 1
        if choice_idx < 0 or choice_idx >= len(platforms):
            console.print("[yellow][INFO] Cancelled.[/yellow]\n")
            return
        
        selected_platform = platforms[choice_idx]
    except ValueError:
        console.print("[red][ERR] Invalid choice.[/red]\n")
        return
    
    # Display services for platform
    platform_services = by_platform[selected_platform]
    console.print(f"\n[bold cyan]Services for {selected_platform.capitalize()}:[/bold cyan]")
    
    table = Table(show_header=True, header_style="bold cyan")
    table.add_column("#", style="yellow", width=5)
    table.add_column("Service ID", style="yellow", width=10)
    table.add_column("Name", style="white", width=30)
    table.add_column("Action", style="cyan", width=12)
    table.add_column("Available", justify="center", style="green", width=10)
    table.add_column("Reward", style="bold green", width=10)
    
    for idx, svc in enumerate(platform_services, 1):
        table.add_row(
            str(idx),
            str(svc.get('id')),
            svc.get('name', 'N/A')[:30],
            svc.get('action', 'N/A'),
            str(svc.get('available', 0)),
            f"${svc.get('reward', 0):.4f}"
        )
    
    console.print(table)
    
    # Select service
    service_choice = console.input(f"\n[cyan]Pilih service (1-{len(platform_services)}):[/cyan] ").strip()
    
    try:
        service_idx = int(service_choice) - 1
        if service_idx < 0 or service_idx >= len(platform_services):
            console.print("[yellow][INFO] Cancelled.[/yellow]\n")
            return
        
        selected_service = platform_services[service_idx]
    except ValueError:
        console.print("[red][ERR] Invalid choice.[/red]\n")
        return
    
    service_id = selected_service.get('id')
    service_name = selected_service.get('name')
    
    # Batch size
    batch_size_input = console.input("\n[cyan]Batch size (1-200, default 10):[/cyan] ").strip()
    try:
        batch_size = int(batch_size_input) if batch_size_input else 10
        batch_size = min(max(batch_size, 1), 200)
    except ValueError:
        batch_size = 10
    
    console.print(f"\n[bold]Running batch automation:[/bold]")
    console.print(f"Platform: [cyan]{selected_platform}[/cyan]")
    console.print(f"Service: [cyan]{service_name}[/cyan] (ID: {service_id})")
    console.print(f"Batch size: [cyan]{batch_size}[/cyan]")
    console.print("\n[yellow][INFO] Mode: SIMULATION (no real actions performed)[/yellow]")
    console.print("[dim]Press Ctrl+C to cancel...[/dim]\n")
    
    # Execute
    executor = get_task_executor(api_client)
    
    try:
        result = executor.run_batch(service_id, selected_platform, batch_size)
        
        if result.get('success'):
            console.print("\n[bold green]✓ Batch Execution Complete![/bold green]")
            console.print(f"Fetched: [cyan]{result.get('total_fetched', 0)}[/cyan] orders")
            console.print(f"Executed: [green]{result.get('total_executed', 0)}[/green] success")
            console.print(f"Reported: [green]{result.get('total_reported', 0)}[/green] completions")
            console.print(f"Failed: [red]{result.get('failed', 0)}[/red]")
            console.print(f"Earnings: [bold green]${result.get('earnings', 0.0):.4f}[/bold green]\n")
            
            log_action("Task Automation", "success", f"Batch completed: {result.get('total_reported', 0)} tasks")
        else:
            console.print(f"\n[red][ERR] Batch failed: {result.get('error', 'Unknown error')}[/red]\n")
            log_action("Task Automation", "error", str(result.get('error')))
    
    except KeyboardInterrupt:
        console.print("\n[yellow][WARN] Cancelled by user.[/yellow]\n")
        log_action("Task Automation", "info", "Cancelled by user")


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
    commands = ['help', 'setup-api', 'info', 'tugas', 'wallet', 'license', 'accounts', 'run', 'ig', 'tiktok', 'github', 'twitter', 'clear', 'exit', 'quit']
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
        
        elif cmd == 'accounts':
            manage_accounts()
        
        elif cmd == 'run':
            run_task_automation()
        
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

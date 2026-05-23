import os
import sys
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from agents.meta_monitor.agent import generate_daily_digest, write_obsidian_note


def run_daily_digest():
    """Run the Meta-Monitor Agent daily digest."""
    print(f"[{datetime.now().isoformat()}] Running daily digest...")
    
    digest = generate_daily_digest()
    
    vault_path = os.getenv(
        'OBSIDIAN_VAULT_PATH',
        os.path.expanduser('~/Obsidian/Main')
    )
    
    if write_obsidian_note(digest, vault_path):
        print(f"✅ Digest written to {vault_path}")
    else:
        print(f"❌ Failed to write digest to {vault_path}")


def start_scheduler():
    """Start the APScheduler for daily digest."""
    scheduler = BackgroundScheduler()
    
    scheduler.add_job(
        run_daily_digest,
        CronTrigger(hour=8, minute=0),
        id='daily_digest',
        name='Daily Meta-Monitor Digest',
        replace_existing=True
    )
    
    scheduler.start()
    print("Scheduler started. Daily digest scheduled for 08:00")
    
    try:
        while True:
            pass
    except (KeyboardInterrupt, SystemExit):
        scheduler.shutdown()
        print("Scheduler stopped")


if __name__ == '__main__':
    start_scheduler()

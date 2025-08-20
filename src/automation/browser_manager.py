import asyncio
import random
import time
from playwright.async_api import async_playwright
from src.models.user import db
from src.models.task import Task, ViewLog, Proxy
from datetime import datetime

class BrowserManager:
    def __init__(self):
        self.user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:121.0) Gecko/20100101 Firefox/121.0",
            "Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Mobile/15E148 Safari/604.1",
            "Mozilla/5.0 (iPad; CPU OS 17_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Mobile/15E148 Safari/604.1",
            "Mozilla/5.0 (Linux; Android 14; SM-G998B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36"
        ]
        
        self.viewports = [
            {"width": 1920, "height": 1080},
            {"width": 1366, "height": 768},
            {"width": 1440, "height": 900},
            {"width": 1536, "height": 864},
            {"width": 375, "height": 667},  # iPhone SE
            {"width": 414, "height": 896},  # iPhone 11
            {"width": 390, "height": 844},  # iPhone 12/13
            {"width": 768, "height": 1024}, # iPad
        ]

    def get_random_user_agent(self):
        """Get a random user agent string"""
        return random.choice(self.user_agents)

    def get_random_viewport(self):
        """Get a random viewport size"""
        return random.choice(self.viewports)

    async def check_proxy_health(self, proxy):
        """Checks if a proxy is healthy by attempting to connect to a reliable website."""
        try:
            async with async_playwright() as p:
                browser_args = {
                    'headless': True,
                    'args': ['--no-sandbox', '--disable-dev-shm-usage']
                }
                proxy_config = {
                    'server': f"{proxy.proxy_type.lower()}://{proxy.ip}:{proxy.port}"
                }
                if proxy.username and proxy.password:
                    proxy_config['username'] = proxy.username
                    proxy_config['password'] = proxy.password
                browser_args['proxy'] = proxy_config

                browser = await p.chromium.launch(**browser_args)
                page = await browser.new_page()
                start_time = time.time()
                await page.goto("https://www.google.com", timeout=10000) # 10 seconds timeout for proxy check
                end_time = time.time()
                await browser.close()
                print(f"Proxy {proxy.ip}:{proxy.port} is healthy. Latency: {end_time - start_time:.2f}s")
                return True
        except Exception as e:
            print(f"Proxy {proxy.ip}:{proxy.port} failed health check: {type(e).__name__}: {e}")
            return False

    async def get_active_proxy(self):
        """Get an active and healthy proxy from the database."""
        proxies = Proxy.query.filter_by(is_active=True).all()
        if not proxies:
            print("No active proxies found in the database.")
            return None
        
        random.shuffle(proxies) # Shuffle to avoid always picking the same ones

        for proxy in proxies:
            if await self.check_proxy_health(proxy):
                return proxy
            else:
                # Mark proxy as inactive if it fails health check
                proxy.is_active = False
                db.session.commit()
                print(f"Proxy {proxy.ip}:{proxy.port} marked as inactive due to health check failure.")
        
        print("No healthy proxies available.")
        return None
    async def simulate_human_behavior(self, page):
        """Simulate human-like behavior on the page"""
        try:
            # Random scroll
            for _ in range(random.randint(1, 3)):
                await page.mouse.wheel(0, random.randint(100, 500))
                await asyncio.sleep(random.uniform(0.5, 2.0))
            
            # Random mouse movements
            for _ in range(random.randint(2, 5)):
                x = random.randint(100, 800)
                y = random.randint(100, 600)
                await page.mouse.move(x, y)
                await asyncio.sleep(random.uniform(0.2, 1.0))
            
            # Random pause
            await asyncio.sleep(random.uniform(1.0, 3.0))
            
        except Exception as e:
            print(f"Error in simulate_human_behavior: {type(e).__name__}: {e}")

    async def watch_video(self, page, platform):
        """Simulate watching a video on the specified platform"""
        try:
            if platform == 'tiktok':
                # Wait for TikTok video to load
                await page.wait_for_selector('video', timeout=10000)
                
                # Get video element
                video = await page.query_selector('video')
                if video:
                    # Click play if needed
                    await video.click()
                    
                    # Wait for video to start playing
                    await asyncio.sleep(2)
                    
                    # Watch for a random duration (15-45 seconds)
                    watch_duration = random.randint(15, 45)
                    await asyncio.sleep(watch_duration)
                    
                    return watch_duration
                    
            elif platform == 'kwai':
                # Wait for Kwai video to load
                await page.wait_for_selector('video', timeout=10000)
                
                # Similar logic for Kwai
                video = await page.query_selector('video')
                if video:
                    await video.click()
                    await asyncio.sleep(2)
                    
                    watch_duration = random.randint(15, 45)
                    await asyncio.sleep(watch_duration)
                    
                    return watch_duration
            
            return 0
            
        except Exception as e:
            print(f"Error watching video: {type(e).__name__}: {e}")
            return 0

    async def generate_view(self, task_id, video_url, platform):
        """Generate a single view for a video"""
        proxy = await self.get_active_proxy()
        user_agent = self.get_random_user_agent()
        viewport = self.get_random_viewport()
        
        view_log = ViewLog(
            task_id=task_id,
            proxy_ip=proxy.ip if proxy else None,
            user_agent=user_agent
        )
        
        try:
            async with async_playwright() as p:
                # Configure browser with proxy if available
                browser_args = {
                    'headless': True, # Set to False for debugging to see the browser
                    'args': ['--no-sandbox', '--disable-dev-shm-usage']
                }
                
                if proxy:
                    proxy_config = {
                        'server': f"{proxy.proxy_type.lower()}://{proxy.ip}:{proxy.port}"
                    }
                    if proxy.username and proxy.password:
                        proxy_config['username'] = proxy.username
                        proxy_config['password'] = proxy.password
                    
                    browser_args['proxy'] = proxy_config
                
                browser = await p.chromium.launch(**browser_args)
                
                context = await browser.new_context(
                    user_agent=user_agent,
                    viewport=viewport
                )
                
                page = await context.new_page()
                
                # Navigate to video URL                await page.goto(video_url, timeout=60000)                
                # Simulate human behavior
                await self.simulate_human_behavior(page)
                
                # Watch the video
                watch_duration = await self.watch_video(page, platform)
                
                # More human behavior after watching
                await self.simulate_human_behavior(page)
                
                # Update view log
                view_log.view_duration = watch_duration
                view_log.success = True
                
                # Update proxy last used time and success rate
                if proxy:
                    proxy.last_used = datetime.utcnow()
                    # Simple success rate calculation (could be improved)
                    proxy.success_rate = min(1.0, proxy.success_rate + 0.01)
                
                await browser.close()
                
        except Exception as e:
            view_log.success = False
            view_log.error_message = str(e)
            
            # Update proxy success rate on failure
            if proxy:
                proxy.success_rate = max(0.0, proxy.success_rate - 0.1)
                if proxy.success_rate < 0.3:
                    proxy.is_active = False
        
        finally:
            # Save view log to database
            db.session.add(view_log)
            db.session.commit()
            
            return view_log.success

    async def process_task(self, task_id):
        """Process a complete task by generating multiple views"""
        task = Task.query.get(task_id)
        if not task:
            return False
        
        try:
            task.status = 'running'
            db.session.commit()
            
            successful_views = 0
            
            for i in range(task.target_views):
                success = await self.generate_view(task_id, task.video_url, task.platform)
                
                if success:
                    successful_views += 1
                    task.completed_views = successful_views
                    db.session.commit()
                
                # Random delay between views to avoid detection
                await asyncio.sleep(random.uniform(5, 15))
            
            # Mark task as completed
            task.status = 'completed'
            task.updated_at = datetime.utcnow()
            db.session.commit()
            
            return True
            
        except Exception as e:
            task.status = 'failed'
            task.updated_at = datetime.utcnow()
            db.session.commit()
            print(f"Error processing task {task_id}: {type(e).__name__}: {e}")
            return False

# Global browser manager instance
browser_manager = BrowserManager()

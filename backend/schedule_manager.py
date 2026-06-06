import logging
from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler
from typing import Callable, Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ScheduleManager:
    """
    Schedule and alarm management
    Manages user schedules, alarms, and reminders
    """
    
    def __init__(self):
        self.scheduler = BackgroundScheduler()
        self.alarms = {}
        self.schedules = {}
        self.scheduler.start()
        logger.info("Schedule manager initialized")
    
    def add_alarm(self, alarm_name: str, alarm_time: str, callback: Callable = None, 
                  repeat_daily: bool = False) -> bool:
        """
        Add an alarm
        Args:
            alarm_name: Name of alarm
            alarm_time: Time in HH:MM format
            callback: Function to call when alarm goes off
            repeat_daily: Whether to repeat daily
        """
        try:
            logger.info(f"Adding alarm: {alarm_name} at {alarm_time}")
            
            alarm_data = {
                'name': alarm_name,
                'time': alarm_time,
                'enabled': True,
                'created_at': datetime.now(),
                'repeat_daily': repeat_daily
            }
            
            self.alarms[alarm_name] = alarm_data
            
            # Schedule the alarm
            if repeat_daily:
                hour, minute = map(int, alarm_time.split(':'))
                self.scheduler.add_job(
                    self._trigger_alarm,
                    'cron',
                    hour=hour,
                    minute=minute,
                    args=[alarm_name, callback],
                    id=f"alarm_{alarm_name}"
                )
            else:
                # One-time alarm
                self.scheduler.add_job(
                    self._trigger_alarm,
                    'date',
                    run_date=self._parse_alarm_time(alarm_time),
                    args=[alarm_name, callback],
                    id=f"alarm_{alarm_name}"
                )
            
            return True
        except Exception as e:
            logger.error(f"Error adding alarm: {e}")
            return False
    
    def _trigger_alarm(self, alarm_name: str, callback: Optional[Callable] = None):
        """Trigger an alarm"""
        try:
            logger.info(f"Alarm triggered: {alarm_name}")
            if callback:
                callback(alarm_name)
        except Exception as e:
            logger.error(f"Error triggering alarm: {e}")
    
    def _parse_alarm_time(self, time_str: str) -> datetime:
        """Parse alarm time string"""
        try:
            hour, minute = map(int, time_str.split(':'))
            now = datetime.now()
            alarm_time = now.replace(hour=hour, minute=minute, second=0)
            
            # If time has passed today, schedule for tomorrow
            if alarm_time < now:
                alarm_time += timedelta(days=1)
            
            return alarm_time
        except Exception as e:
            logger.error(f"Error parsing alarm time: {e}")
            return None
    
    def remove_alarm(self, alarm_name: str) -> bool:
        """Remove an alarm"""
        try:
            if alarm_name in self.alarms:
                self.scheduler.remove_job(f"alarm_{alarm_name}")
                del self.alarms[alarm_name]
                logger.info(f"Alarm removed: {alarm_name}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error removing alarm: {e}")
            return False
    
    def get_alarms(self) -> list:
        """Get all alarms"""
        return [
            {
                'name': name,
                'time': data['time'],
                'enabled': data['enabled'],
                'repeat_daily': data['repeat_daily']
            }
            for name, data in self.alarms.items()
        ]
    
    def add_event(self, event_name: str, event_date: str, event_time: str = None, 
                  description: str = None, callback: Callable = None) -> bool:
        """
        Add a scheduled event
        Args:
            event_name: Name of event
            event_date: Date in YYYY-MM-DD format
            event_time: Time in HH:MM format
            description: Event description
            callback: Function to call when event occurs
        """
        try:
            logger.info(f"Adding event: {event_name} on {event_date}")
            
            event_data = {
                'name': event_name,
                'date': event_date,
                'time': event_time,
                'description': description,
                'created_at': datetime.now()
            }
            
            self.schedules[event_name] = event_data
            
            # Schedule the event
            if event_time:
                schedule_datetime = datetime.strptime(f"{event_date} {event_time}", "%Y-%m-%d %H:%M")
            else:
                schedule_datetime = datetime.strptime(event_date, "%Y-%m-%d")
            
            self.scheduler.add_job(
                self._trigger_event,
                'date',
                run_date=schedule_datetime,
                args=[event_name, callback],
                id=f"event_{event_name}"
            )
            
            return True
        except Exception as e:
            logger.error(f"Error adding event: {e}")
            return False
    
    def _trigger_event(self, event_name: str, callback: Optional[Callable] = None):
        """Trigger a scheduled event"""
        try:
            logger.info(f"Event triggered: {event_name}")
            if callback:
                callback(event_name)
        except Exception as e:
            logger.error(f"Error triggering event: {e}")
    
    def get_upcoming_events(self, days: int = 7) -> list:
        """Get upcoming events"""
        try:
            upcoming = []
            now = datetime.now()
            cutoff = now + timedelta(days=days)
            
            for event_name, event_data in self.schedules.items():
                event_datetime = datetime.strptime(event_data['date'], "%Y-%m-%d")
                if now <= event_datetime <= cutoff:
                    upcoming.append({
                        'name': event_name,
                        'date': event_data['date'],
                        'time': event_data['time'],
                        'description': event_data['description']
                    })
            
            return sorted(upcoming, key=lambda x: x['date'])
        except Exception as e:
            logger.error(f"Error getting upcoming events: {e}")
            return []
    
    def shutdown(self):
        """Shutdown scheduler"""
        try:
            self.scheduler.shutdown()
            logger.info("Schedule manager shutdown")
        except Exception as e:
            logger.error(f"Error shutting down scheduler: {e}")

# Global schedule manager instance
schedule_manager = ScheduleManager()

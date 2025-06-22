#!/usr/bin/env python3
"""
Internationalization System for Advanced System Analyzer
Supports multiple languages and download statistics
"""

import json
import os
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import logging

class I18nManager:
    """Internationalization manager with download statistics"""
    
    def __init__(self, db_path: str = "download_stats.db"):
        self.db_path = db_path
        self.translations = {}
        self.supported_languages = [
            'en', 'nl', 'de', 'fr', 'es', 'it', 'pt', 'ru', 'zh', 'ja', 'ko',
            'ar', 'hi', 'tr', 'pl', 'sv', 'no', 'da', 'fi', 'cs', 'sk', 'hu',
            'ro', 'bg', 'hr', 'sl', 'et', 'lv', 'lt', 'el', 'he', 'th', 'vi',
            'id', 'ms', 'tl', 'bn', 'ur', 'fa', 'ps', 'ku', 'am', 'sw', 'yo',
            'ig', 'ha', 'zu', 'af', 'xh', 'st', 'tn', 'ts', 've', 'nr', 'ss'
        ]
        self.default_language = 'en'
        self._init_database()
        self._load_translations()
    
    def _init_database(self):
        """Initialize SQLite database for download statistics"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Create downloads table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS downloads (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    platform TEXT NOT NULL,
                    language TEXT NOT NULL,
                    ip_address TEXT,
                    user_agent TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    country TEXT,
                    city TEXT
                )
            ''')
            
            # Create page_views table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS page_views (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    page TEXT NOT NULL,
                    language TEXT NOT NULL,
                    ip_address TEXT,
                    user_agent TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    session_id TEXT
                )
            ''')
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            logging.error(f"Database initialization error: {e}")
    
    def _load_translations(self):
        """Load translation files"""
        translations_dir = "translations"
        if not os.path.exists(translations_dir):
            os.makedirs(translations_dir)
            self._create_default_translations()
        
        for lang in self.supported_languages:
            lang_file = os.path.join(translations_dir, f"{lang}.json")
            if os.path.exists(lang_file):
                try:
                    with open(lang_file, 'r', encoding='utf-8') as f:
                        self.translations[lang] = json.load(f)
                except Exception as e:
                    logging.error(f"Error loading {lang} translations: {e}")
            else:
                # Create basic translation file
                self._create_basic_translation(lang)
    
    def _create_default_translations(self):
        """Create default translation files"""
        default_translations = {
            'title': 'Advanced System Analyzer',
            'dashboard': 'Dashboard',
            'system_analysis': 'System Analysis',
            'health_check': 'Health Check',
            'cleanup': 'System Cleanup',
            'downloads': 'Downloads',
            'statistics': 'Statistics',
            'documentation': 'Documentation',
            'language': 'Language',
            'start_analysis': 'Start Analysis',
            'analysis_running': 'Analysis Running...',
            'system_health': 'System Health',
            'cpu_usage': 'CPU Usage',
            'memory_usage': 'Memory Usage',
            'disk_usage': 'Disk Usage',
            'network_status': 'Network Status',
            'processes': 'Processes',
            'cleanup_system': 'Cleanup System',
            'download_for': 'Download for',
            'total_downloads': 'Total Downloads',
            'today_downloads': 'Today\'s Downloads',
            'popular_platforms': 'Popular Platforms',
            'popular_languages': 'Popular Languages',
            'visitor_statistics': 'Visitor Statistics',
            'download_linux': 'Download for Linux',
            'download_windows': 'Download for Windows',
            'download_macos': 'Download for macOS',
            'download_source': 'Download Source Code',
            'download_docker': 'Download Docker Image',
            'help_guide': 'Help Guide',
            'api_documentation': 'API Documentation',
            'cleanup_completed': 'Cleanup Completed',
            'online': 'Online',
            'download_report': 'Download Report'
        }
        
        # Create translation files for all supported languages
        for lang in self.supported_languages:
            lang_file = os.path.join("translations", f"{lang}.json")
            if not os.path.exists(lang_file):
                with open(lang_file, 'w', encoding='utf-8') as f:
                    json.dump(default_translations, f, ensure_ascii=False, indent=2)
    
    def _create_basic_translation(self, lang: str):
        """Create basic translation for a language"""
        basic_translations = {
            'title': f'Advanced System Analyzer ({lang.upper()})',
            'dashboard': 'Dashboard',
            'system_analysis': 'System Analysis',
            'health_check': 'Health Check',
            'cleanup': 'System Cleanup',
            'downloads': 'Downloads',
            'statistics': 'Statistics',
            'documentation': 'Documentation',
            'language': 'Language',
            'start_analysis': 'Start Analysis',
            'analysis_running': 'Analysis Running...',
            'system_health': 'System Health',
            'cpu_usage': 'CPU Usage',
            'memory_usage': 'Memory Usage',
            'disk_usage': 'Disk Usage',
            'network_status': 'Network Status',
            'processes': 'Processes',
            'cleanup_system': 'Cleanup System',
            'download_for': 'Download for',
            'total_downloads': 'Total Downloads',
            'today_downloads': 'Today\'s Downloads',
            'popular_platforms': 'Popular Platforms',
            'popular_languages': 'Popular Languages',
            'visitor_statistics': 'Visitor Statistics'
        }
        
        self.translations[lang] = basic_translations
        
        # Save to file
        lang_file = os.path.join("translations", f"{lang}.json")
        with open(lang_file, 'w', encoding='utf-8') as f:
            json.dump(basic_translations, f, ensure_ascii=False, indent=2)
    
    def get_text(self, key: str, language: str | None = None) -> str:
        """Get translated text for a key"""
        if language is None:
            language = self.default_language
        if language not in self.translations:
            language = self.default_language
        
        return self.translations[language].get(key, key)
    
    def record_download(self, platform: str, language: str = 'en', 
                       ip_address: str | None = None, user_agent: str | None = None,
                       country: str | None = None, city: str | None = None):
        """Record a download for statistics"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO downloads (platform, language, ip_address, user_agent, country, city)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (platform, language, ip_address or '', user_agent or '', country or '', city or ''))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            logging.error(f"Error recording download: {e}")
    
    def record_page_view(self, page: str, language: str = 'en',
                        ip_address: str | None = None, user_agent: str | None = None,
                        session_id: str | None = None):
        """Record a page view for statistics"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO page_views (page, language, ip_address, user_agent, session_id)
                VALUES (?, ?, ?, ?, ?)
            ''', (page, language, ip_address or '', user_agent or '', session_id or ''))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            logging.error(f"Error recording page view: {e}")
    
    def get_download_statistics(self, days: int = 30) -> Dict:
        """Get download statistics for the last N days"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Total downloads
            cursor.execute('SELECT COUNT(*) FROM downloads')
            total_downloads = cursor.fetchone()[0]
            
            # Today's downloads
            cursor.execute('''
                SELECT COUNT(*) FROM downloads 
                WHERE DATE(timestamp) = DATE('now')
            ''')
            today_downloads = cursor.fetchone()[0]
            
            # Downloads by platform
            cursor.execute('''
                SELECT platform, COUNT(*) as count 
                FROM downloads 
                GROUP BY platform 
                ORDER BY count DESC
            ''')
            platforms = dict(cursor.fetchall())
            
            # Downloads by language
            cursor.execute('''
                SELECT language, COUNT(*) as count 
                FROM downloads 
                GROUP BY language 
                ORDER BY count DESC
            ''')
            languages = dict(cursor.fetchall())
            
            # Daily downloads for the last N days
            cursor.execute('''
                SELECT DATE(timestamp) as date, COUNT(*) as count 
                FROM downloads 
                WHERE timestamp >= DATE('now', '-{} days')
                GROUP BY DATE(timestamp)
                ORDER BY date
            '''.format(days))
            daily_downloads = dict(cursor.fetchall())
            
            # Total page views
            cursor.execute('SELECT COUNT(*) FROM page_views')
            total_views = cursor.fetchone()[0]
            
            # Today's page views
            cursor.execute('''
                SELECT COUNT(*) FROM page_views 
                WHERE DATE(timestamp) = DATE('now')
            ''')
            today_views = cursor.fetchone()[0]
            
            # Unique visitors (by IP) today
            cursor.execute('''
                SELECT COUNT(DISTINCT ip_address) FROM page_views 
                WHERE DATE(timestamp) = DATE('now') AND ip_address IS NOT NULL
            ''')
            unique_visitors_today = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                'total_downloads': total_downloads,
                'today_downloads': today_downloads,
                'platforms': platforms,
                'languages': languages,
                'daily_downloads': daily_downloads,
                'total_views': total_views,
                'today_views': today_views,
                'unique_visitors_today': unique_visitors_today
            }
            
        except Exception as e:
            logging.error(f"Error getting download statistics: {e}")
            return {}
    
    def get_supported_languages(self) -> List[str]:
        """Get list of supported languages"""
        return self.supported_languages
    
    def get_language_name(self, lang_code: str) -> str:
        """Get language name from language code"""
        language_names = {
            'en': 'English',
            'nl': 'Nederlands',
            'de': 'Deutsch',
            'fr': 'Français',
            'es': 'Español',
            'it': 'Italiano',
            'pt': 'Português',
            'ru': 'Русский',
            'zh': '中文',
            'ja': '日本語',
            'ko': '한국어',
            'ar': 'العربية',
            'hi': 'हिन्दी',
            'tr': 'Türkçe',
            'pl': 'Polski',
            'sv': 'Svenska',
            'no': 'Norsk',
            'da': 'Dansk',
            'fi': 'Suomi',
            'cs': 'Čeština',
            'sk': 'Slovenčina',
            'hu': 'Magyar',
            'ro': 'Română',
            'bg': 'Български',
            'hr': 'Hrvatski',
            'sl': 'Slovenščina',
            'et': 'Eesti',
            'lv': 'Latviešu',
            'lt': 'Lietuvių',
            'el': 'Ελληνικά',
            'he': 'עברית',
            'th': 'ไทย',
            'vi': 'Tiếng Việt',
            'id': 'Bahasa Indonesia',
            'ms': 'Bahasa Melayu',
            'tl': 'Tagalog',
            'bn': 'বাংলা',
            'ur': 'اردو',
            'fa': 'فارسی',
            'ps': 'پښتو',
            'ku': 'کوردی',
            'am': 'አማርኛ',
            'sw': 'Kiswahili',
            'yo': 'Yorùbá',
            'ig': 'Igbo',
            'ha': 'Hausa',
            'zu': 'isiZulu',
            'af': 'Afrikaans',
            'xh': 'isiXhosa',
            'st': 'Sesotho',
            'tn': 'Setswana',
            'ts': 'Xitsonga',
            've': 'Tshivenda',
            'nr': 'isiNdebele',
            'ss': 'siSwati'
        }
        return language_names.get(lang_code, lang_code.upper())

# Global instance
i18n_manager = I18nManager() 
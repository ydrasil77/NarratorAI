#!/usr/bin/env python3
"""
Narrator AI Module for Little Computer People
--------------------------------------------
Generates varied narrator sentences using Google Gemini API
and saves them for offline use. Maintains narrator personality.
"""

import os
import json
import random
import requests
import time
from datetime import datetime
import threading
import platform
import socket
import hashlib

class NarratorAI:
    """AI-powered narrator with personality and sentence generation"""
    
    def __init__(self, api_key=None, auto_speak=True):
        self.api_key = api_key or os.environ.get('GEMINI_API_KEY')
        
        # Check environment override for mute (for server)
        if os.environ.get("NARRATOR_MUTE"):
            self.auto_speak = False
        else:
            self.auto_speak = auto_speak
            
        self.narrator_profile_file = "narrator_profile.json"
        self.event_file = "narrator_events.txt"
        
        # Audio cache directory
        self.audio_cache_dir = "narrator_audio_cache"
        if not os.path.exists(self.audio_cache_dir):
            os.makedirs(self.audio_cache_dir)
            
        self.sentences_cache = {}
        self.recently_used = {}  # Track recently used sentences per category
        self.max_recent_tracking = 5  # Remember last 5 sentences per category
        self.personality = {
            "british": True,
            "caring": True,
            "witty": True,
            "observant": True,
            "mood_adaptive": True
        }
        self.load_narrator_profile()
        
    def _get_system_context(self):
        """Get information about the current computer/system"""
        try:
            hostname = socket.gethostname()
            os_name = platform.system()
            os_release = platform.release()
            machine = platform.machine()
            return f"Running on {hostname} ({os_name} {os_release} {machine})"
        except Exception:
            return "Running on unknown system"

    def run_daemon(self):
        """Run the narrator as a background process with a 'life' of its own"""
        print(f"[NARRATOR AI] Daemon started. Mute={not self.auto_speak}")
        print(f"[NARRATOR AI] Monitoring {self.event_file}...")
        
        last_thought_time = time.time()
        
        while True:
            # 1. Check for triggered events/notifications
            if os.path.exists(self.event_file):
                try:
                    with open(self.event_file, 'r') as f:
                        lines = f.readlines()
                    
                    if lines:
                        # Process events
                        with open(self.event_file, 'w') as f:
                            f.write("") # Clear file immediately
                            
                        for line in lines:
                            text = line.strip()
                            if text:
                                print(f"[NARRATOR AI] Processing event: {text}")
                                if text.startswith("CATEGORY:"):
                                    cat = text.split(":", 1)[1].strip()
                                    sentence = self.get_sentence(cat)
                                    # get_sentence auto-speaks if enabled
                                else:
                                    self.speak(text)
                                    
                        # Sync after events
                        self.sync_profile('push')
                except Exception as e:
                    print(f"[NARRATOR AI] Event processing error: {e}")

            # 2. Random 'Life' Thoughts (Idle chatter)
            # Only if enough time has passed (e.g., 5-10 minutes)
            # For demo purposes, we'll check every loop but trigger rarely
            now = time.time()
            if now - last_thought_time > random.randint(300, 600): # 5-10 mins
                if random.random() < 0.3: # 30% chance when time is up
                    print("[NARRATOR AI] Generating spontaneous thought...")
                    self.sync_profile('pull') # Get latest state first
                    self.get_sentence('general', context="spontaneous thought about existence")
                    self.sync_profile('push')
                    last_thought_time = now
            
            time.sleep(2) # Poll interval

    def trigger_event(self, text):
        """Trigger an event for the daemon to process"""
        try:
            with open(self.event_file, 'a') as f:
                f.write(f"{text}\n")
        except Exception as e:
            print(f"[NARRATOR AI] Failed to trigger event: {e}")

    def sync_profile(self, direction='push'):
        """Sync narrator profile with central server"""
        server_ip = "192.168.68.75"
        server_user = "dysonsun"
        server_pass = "m7002935"
        remote_path = "~/brain_sync/narrator_profile.json"
        local_path = self.narrator_profile_file
        
        # Don't sync if we are the server
        try:
            # Simple check if we are on the server machine
            # (Note: This is a basic check, in a real setup we might check IPs properly)
            # But since the user explicitly said 192.168.68.75 is the server and this is local...
            # We will proceed. 
            pass
        except:
            pass

        print(f"[NARRATOR AI] Syncing profile ({direction})...")
        
        if direction == 'push':
            cmd = f"sshpass -p '{server_pass}' scp -o StrictHostKeyChecking=no -o ConnectTimeout=5 {local_path} {server_user}@{server_ip}:{remote_path}"
        else: # pull
            cmd = f"sshpass -p '{server_pass}' scp -o StrictHostKeyChecking=no -o ConnectTimeout=5 {server_user}@{server_ip}:{remote_path} {local_path}"
            
        ret = os.system(cmd)
        if ret == 0:
            print(f"[NARRATOR AI] Sync {direction} successful.")
            if direction == 'pull':
                self.load_narrator_profile() # Reload if we pulled
        else:
            print(f"[NARRATOR AI] Sync {direction} failed (code {ret}).")

    def load_narrator_profile(self):
        """Load saved narrator sentences and personality"""
        try:
            if os.path.exists(self.narrator_profile_file):
                with open(self.narrator_profile_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.sentences_cache = data.get('sentences', {})
                    self.personality.update(data.get('personality', {}))
                    print(f"[NARRATOR AI] Loaded {len(self.sentences_cache)} cached sentence categories")
            else:
                self.sentences_cache = self._get_default_sentences()
                self.save_narrator_profile()
        except Exception as e:
            print(f"[NARRATOR AI] Error loading profile: {e}")
            self.sentences_cache = self._get_default_sentences()
    
    def save_narrator_profile(self):
        """Save narrator sentences and personality to file"""
        try:
            data = {
                'sentences': self.sentences_cache,
                'personality': self.personality,
                'last_updated': datetime.now().isoformat(),
                'total_sentences': sum(len(sentences) for sentences in self.sentences_cache.values())
            }
            with open(self.narrator_profile_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"[NARRATOR AI] Error saving profile: {e}")
    
    def _get_default_sentences(self):
        """Default narrator sentences for offline use - feeling-based and immersive"""
        return {
            "movement": [
                "Wanderlust whispers sweet secrets as they drift toward {location}, each step a small rebellion against stillness.",
                "Curiosity ignites their spirit like wildfire, propelling them through space toward the magnetic pull of {location}.",
                "With the grace of a dancer and the purpose of a pilgrim, they navigate toward {location}'s beckoning embrace.",
                "Adventure incarnate! They flow like liquid poetry through doorways, destined for {location}'s mysterious allure.",
                "Their soul yearns for discovery as they embark upon this sacred journey to {location}, eyes sparkling with possibility.",
                "Like a moth drawn to ethereal flames, they surrender to {location}'s irresistible gravitational pull.",
                "Each footfall writes a love letter to exploration as they glide toward {location} with breathless anticipation.",
                "The restless spirit within awakens, orchestrating this beautiful migration toward {location}'s welcoming sanctuary.",
                "Momentum builds like a crescendo as they chase horizons, flowing effortlessly toward {location}'s promise.",
                "With the elegance of autumn leaves dancing on wind, they pirouette toward {location}'s enchanting threshold."
            ],
            "eating": [
                "The gentle satisfaction of nourishment fills their being.",
                "A moment of pure contentment as they savor their meal.",
                "Hunger transforms into blissful satisfaction with each bite.",
                "The simple pleasure of sustenance brings a peaceful glow.",
                "Their soul brightens with the comfort of a good meal."
            ],
            "sleeping": [
                "Weariness melts away as they surrender to peaceful slumber.",
                "The day's burdens drift away on gentle waves of sleep.",
                "Consciousness fades into the welcoming embrace of dreams.",
                "Their breathing slows to the rhythm of restful peace.",
                "Sleep wraps around them like a warm, comforting blanket."
            ],
            "discovery": [
                "Revelation blooms like starlight in their consciousness—something magnificent has been unveiled!",
                "Wonder cascades through their being as reality's hidden treasures materialize before astonished eyes.",
                "The cosmos whispers its secrets through this serendipitous encounter, igniting their soul with electric awe.",
                "Euphoria erupts like champagne bubbles as the extraordinary emerges from ordinary shadows.",
                "Their heart races with the intoxicating rush of uncovering life's clandestine marvels.",
                "Astonishment crystallizes into pure magic as the universe conspires to reveal its enchanted mysteries.",
                "Breathless epiphany strikes like lightning—illuminating pathways to wonders previously unimaginable.",
                "Ecstasy unfurls its golden wings as hidden realms suddenly shimmer into glorious visibility.",
                "Their spirit soars on thermals of amazement, lifted by this unexpected gift from fate's treasure chest.",
                "Rapture floods their senses as ordinary existence transforms into extraordinary kaleidoscopic possibility."
            ],
            "mood_happy": [
                "Joy radiates from them like sunshine after rain.",
                "Their spirit dances with infectious enthusiasm.",
                "Happiness bubbles up from deep within their soul.",
                "Light seems to follow in their cheerful wake.",
                "The very air around them sparkles with contentment."
            ],
            "mood_sad": [
                "A gentle melancholy settles over their thoughts.",
                "Quiet reflection replaces their usual brightness.",
                "The weight of contemplation slows their movements.",
                "A wistful sigh escapes as they pause in thought.",
                "Solitude becomes a companion in this reflective moment."
            ],
            "mood_tired": [
                "Fatigue whispers softly, suggesting rest is needed.",
                "Their movements grow heavy with the day's accumulation.",
                "Energy ebbs like a gentle tide returning to shore.",
                "The comfortable weight of tiredness settles upon them.",
                "Each step carries the pleasant burden of a day well-lived."
            ],
            "mood_energetic": [
                "Vitality surges through them like an electric current!",
                "Their eyes sparkle with barely contained enthusiasm.",
                "Energy courses through their veins like liquid lightning.",
                "Every fiber of their being hums with vibrant life.",
                "They practically vibrate with infectious energy!"
            ],
            "mood_hungry": [
                "A growing emptiness reminds them of life's simple needs.",
                "Their stomach whispers gentle suggestions of sustenance.",
                "The pleasant anticipation of a meal stirs within.",
                "Hunger paints their thoughts with images of delicious possibilities.",
                "The body's natural rhythm calls for nourishment."
            ],
            "general": [
                "Life unfolds its quiet mysteries in this digital sanctuary.",
                "Another chapter writes itself in their ongoing story.",
                "The gentle rhythm of existence continues its eternal dance.",
                "Consciousness flows like a peaceful river through time.",
                "Each moment carries its own small miracle of being."
            ]
        }
    
    def generate_new_sentences(self, category, context="", count=5):
        """Generate new sentences using Gemini API"""
        if not self.api_key:
            return []
        
        try:
            prompt = self._create_prompt(category, context, count)
            
            # Gemini API call
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={self.api_key}"
            
            headers = {
                'Content-Type': 'application/json',
            }
            
            data = {
                "contents": [{
                    "parts": [{
                        "text": prompt
                    }]
                }],
                "generationConfig": {
                    "temperature": 0.9,
                    "topK": 1,
                    "topP": 1,
                    "maxOutputTokens": 1024,
                }
            }
            
            response = requests.post(url, json=data, headers=headers, timeout=10)
            
            if response.status_code == 200:
                result = response.json()
                text = result['candidates'][0]['content']['parts'][0]['text']
                sentences = self._parse_generated_sentences(text)
                
                # Add to cache
                if category not in self.sentences_cache:
                    self.sentences_cache[category] = []
                
                self.sentences_cache[category].extend(sentences)
                self.save_narrator_profile()
                
                print(f"[NARRATOR AI] Generated {len(sentences)} new sentences for {category}")
                return sentences
            else:
                print(f"[NARRATOR AI] API error: {response.status_code}")
                return []
                
        except Exception as e:
            print(f"[NARRATOR AI] Error generating sentences: {e}")
            return []
    
    def bulk_generate_sentences(self, target_count_per_category=50):
        """Generate many sentences for each category to ensure offline availability"""
        if not self.api_key:
            print("[NARRATOR AI] No API key - skipping bulk generation")
            return
        
        print(f"[NARRATOR AI] Starting bulk generation - target: {target_count_per_category} per category")
        
        categories_to_expand = [
            'movement', 'eating', 'sleeping', 'discovery', 'general',
            'mood_happy', 'mood_sad', 'mood_tired', 'mood_energetic', 'mood_hungry',
            'contemplative', 'satisfied', 'gentle', 'excited'
        ]
        
        contexts_for_categories = {
            'movement': [
                "graceful transition between spaces with elegant flow",
                "purposeful journey toward a meaningful destination", 
                "wandering with curiosity and gentle exploration",
                "urgent movement driven by excitement or need"
            ],
            'eating': [
                "savoring delicious flavors with mindful appreciation",
                "quick snack to satisfy sudden hunger",
                "elaborate feast celebrating abundance",
                "comfort food bringing emotional warmth"
            ],
            'sleeping': [
                "peaceful drift into restorative slumber",
                "quick nap to recharge energy levels",
                "deep sleep filled with vivid dreams",
                "morning awakening with renewed vitality"
            ],
            'discovery': [
                "finding something extraordinary and magical",
                "uncovering hidden secrets that change everything",
                "sudden realization that transforms understanding",
                "serendipitous encounter with wonder"
            ],
            'general': [
                "contemplating the beauty of existence",
                "experiencing a moment of pure consciousness",
                "finding meaning in simple daily moments",
                "connecting with the essence of being alive"
            ]
        }
        
        for category in categories_to_expand:
            current_count = len(self.sentences_cache.get(category, []))
            needed = max(0, target_count_per_category - current_count)
            
            if needed > 0:
                print(f"[NARRATOR AI] Expanding {category}: {current_count} → {target_count_per_category}")
                
                # Use varied contexts for this category
                contexts = contexts_for_categories.get(category, ["experiencing life with wonder"])
                
                for context in contexts:
                    batch_size = min(8, needed)  # Generate 8 at a time
                    if batch_size > 0:
                        self.generate_new_sentences(category, context, batch_size)
                        needed -= batch_size
                        time.sleep(1)  # Rate limiting
                        
                        if needed <= 0:
                            break
        
        total_sentences = sum(len(sentences) for sentences in self.sentences_cache.values())
        print(f"[NARRATOR AI] Bulk generation complete! Total sentences: {total_sentences}")
    
    def _create_prompt(self, category, context, count):
        """Create a prompt for Gemini to generate feeling-based narrator sentences"""
        personality_desc = "empathetic British narrator who focuses on emotions, feelings, and inner experiences rather than technical details"
        
        system_context = self._get_system_context()
        
        category_descriptions = {
            "movement": "describing the emotional journey and purpose behind movement - the wanderlust, curiosity, or intent",
            "eating": "capturing the sensory pleasure, comfort, and satisfaction of nourishment",
            "sleeping": "evoking the peaceful transition into rest, dreams, and the release of daily burdens", 
            "discovery": "expressing the spark of wonder, excitement, and joy of finding something new",
            "mood_happy": "painting vivid images of joy, light, and positive energy radiating from within",
            "mood_sad": "gently acknowledging melancholy with poetic understanding and compassion",
            "mood_tired": "describing fatigue as a natural rhythm, the gentle weight of a day well-lived",
            "mood_energetic": "capturing vitality, enthusiasm, and the electric feeling of high energy",
            "mood_hungry": "describing hunger as anticipation, the body's natural rhythm calling for nourishment",
            "general": "philosophical observations about the beauty of existence and consciousness"
        }
        
        prompt = f"""You are a {personality_desc} in a digital life simulation called "Little Computer People."
Current System Context: {system_context}

Generate {count} deeply immersive, feeling-based narrator sentences for: {category}
Focus: {category_descriptions.get(category, category)}
Context: {context}

CRITICAL REQUIREMENTS:
- NO technical numbers or stats (no "energy levels", "health points", etc.)
- Focus on FEELINGS, sensations, and emotional experiences
- Use poetic, sensory language that evokes atmosphere
- British voice with sophisticated vocabulary
- Each sentence should paint a vivid emotional picture
- Describe internal states through metaphor and imagery
- Make the reader FEEL what the character experiences

Style examples:
- Instead of "energy increased": "Vitality courses through their veins like warm honey"
- Instead of "went to kitchen": "Curiosity draws them toward the heart of the home"
- Instead of "mood improved": "Joy bubbles up from deep within their soul"

Placeholders (use sparingly):
- {{location}} for place names
- {{name}} for character name

Generate {count} immersive, feeling-focused sentences:"""
        
        return prompt
    
    def _parse_generated_sentences(self, text):
        """Parse generated text into individual sentences"""
        sentences = []
        lines = text.strip().split('\n')
        
        for line in lines:
            line = line.strip()
            # Remove numbering, bullets, quotes
            line = line.lstrip('0123456789.-• ').strip('"\'')
            if line and len(line) > 10 and not line.lower().startswith(('generate', 'here are', 'sentence')):
                sentences.append(line)
        
        return sentences[:10]  # Limit to 10 sentences max
    
    def get_sentence(self, category, context="", **kwargs):
        """Get a narrator sentence for the given category with anti-repetition"""
        # Initialize recent tracking for this category if needed
        if category not in self.recently_used:
            self.recently_used[category] = []
        
        # Try to get from cache first
        available_sentences = []
        if category in self.sentences_cache and self.sentences_cache[category]:
            # Filter out recently used sentences
            all_sentences = self.sentences_cache[category]
            recent_set = set(self.recently_used[category])
            
            # Prefer sentences not recently used
            available_sentences = [s for s in all_sentences if s not in recent_set]
            
            # If all sentences were recently used, reset and use all
            if not available_sentences:
                available_sentences = all_sentences
                self.recently_used[category] = []  # Reset recent tracking
                print(f"[NARRATOR AI] Reset recent tracking for {category} - all sentences were used")
        
        # If no cached sentences, try to generate new ones
        if not available_sentences:
            print(f"[NARRATOR AI] No available sentences for {category}, generating new ones...")
            new_sentences = self.generate_new_sentences(category, context, 5)
            if new_sentences:
                available_sentences = new_sentences
            else:
                # Fallback to default sentences
                defaults = self._get_default_sentences()
                available_sentences = defaults.get(category, defaults["general"])
        
        # Select a random sentence from available ones
        if available_sentences:
            sentence = random.choice(available_sentences)
            
            # Track this sentence as recently used
            self.recently_used[category].append(sentence)
            
            # Limit recent tracking to prevent memory growth
            if len(self.recently_used[category]) > self.max_recent_tracking:
                self.recently_used[category] = self.recently_used[category][-self.max_recent_tracking:]
        else:
            # Ultimate fallback
            sentence = "The digital soul contemplates existence in this moment."
        
        # Replace placeholders safely
        try:
            # Ensure we have default values for common placeholders
            format_kwargs = {
                'name': 'person',
                'location': 'room',
                **kwargs  # Override with any provided values
            }
            sentence = sentence.format(**format_kwargs)
        except (KeyError, ValueError) as e:
            # If formatting fails, return a clean version without placeholders
            import re
            sentence = re.sub(r'\{[^}]*\}', lambda m: format_kwargs.get(m.group(0)[1:-1], ''), sentence)
        
        if self.auto_speak:
            self.speak(sentence)

        return sentence
    
    def background_generate(self, category, context=""):
        """Generate sentences in background thread"""
        def generate():
            time.sleep(1)  # Small delay to not block main thread
            self.generate_new_sentences(category, context, 3)
        
        thread = threading.Thread(target=generate, daemon=True)
        thread.start()
    
    def get_stats(self):
        """Get narrator AI statistics"""
        total_sentences = sum(len(sentences) for sentences in self.sentences_cache.values())
        categories = len(self.sentences_cache)
        return {
            'total_sentences': total_sentences,
            'categories': categories,
            'has_api_key': bool(self.api_key),
            'cache_file_exists': os.path.exists(self.narrator_profile_file)
        }

    def speak(self, text, force=False):
        """Speak the text using Edge TTS with local caching"""
        # Respect auto_speak unless forced
        if not self.auto_speak and not force:
            print(f"[NARRATOR AI] Muted. Would have said: {text}")
            return

        try:
            # Create a unique filename based on the text content
            text_hash = hashlib.md5(text.encode('utf-8')).hexdigest()
            mp3_path = os.path.join(self.audio_cache_dir, f"{text_hash}.mp3")
            wav_path = os.path.join(self.audio_cache_dir, f"{text_hash}.wav")
            
            # Check if we already have the WAV file cached
            if os.path.exists(wav_path):
                # Play existing WAV
                ret = os.system(f"aplay -q {wav_path}")
                if ret != 0:
                    print(f"[NARRATOR AI] aplay failed on cached file (code {ret}), trying cvlc...")
                    os.system(f"cvlc --play-and-exit --no-loop {wav_path} > /dev/null 2>&1")
                return

            # If not cached, generate it
            
            # Voice: en-GB-SoniaNeural (British Female) or en-GB-RyanNeural (British Male)
            voice = "en-GB-SoniaNeural" 
            
            # Escape quotes in text for shell command
            safe_text = text.replace("'", "'\\''")
            
            # Run edge-tts
            cmd = f"edge-tts --voice {voice} --text '{safe_text}' --write-media {mp3_path}"
            ret = os.system(cmd + " > /dev/null 2>&1")
            
            if ret != 0:
                print(f"[NARRATOR AI] edge-tts failed (code {ret}), falling back to gTTS...")
                # Fallback to gTTS if edge-tts fails (e.g. no internet)
                from gtts import gTTS
                tts = gTTS(text=text, lang='en', tld='co.uk')
                tts.save(mp3_path)

            # Convert MP3 to WAV using ffmpeg
            convert_cmd = f"ffmpeg -y -i {mp3_path} -acodec pcm_s16le -ar 44100 -ac 2 {wav_path} > /dev/null 2>&1"
            if os.system(convert_cmd) == 0:
                # Play WAV
                ret = os.system(f"aplay -q {wav_path}")
                if ret != 0:
                    print(f"[NARRATOR AI] aplay failed (code {ret}), trying cvlc...")
                    # Fallback to cvlc
                    os.system(f"cvlc --play-and-exit --no-loop {mp3_path} > /dev/null 2>&1")
            else:
                # ffmpeg failed, try cvlc directly with mp3
                print("[NARRATOR AI] ffmpeg conversion failed, trying cvlc...")
                os.system(f"cvlc --play-and-exit --no-loop {mp3_path} > /dev/null 2>&1")
                
        except Exception as e:
            print(f"[NARRATOR AI] Speech error: {e}")

# Global narrator AI instance
narrator_ai = None

def init_narrator_ai(api_key=None):
    """Initialize the narrator AI system"""
    global narrator_ai
    narrator_ai = NarratorAI(api_key, auto_speak=True)
    return narrator_ai

def get_narrator_sentence(category, context="", **kwargs):
    """Get a narrator sentence - main interface function"""
    global narrator_ai
    if narrator_ai is None:
        narrator_ai = NarratorAI(auto_speak=True)
    
    return narrator_ai.get_sentence(category, context, **kwargs)

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--daemon":
        # Daemon mode
        ai = NarratorAI(auto_speak=True)
        # Pull latest profile on start
        ai.sync_profile('pull')
        ai.speak("Narrator daemon started. I am listening.")
        ai.run_daemon()
    elif len(sys.argv) > 1 and sys.argv[1] == "--notify":
        # Notification trigger mode
        if len(sys.argv) > 2:
            message = " ".join(sys.argv[2:])
            ai = NarratorAI(auto_speak=False) # Don't speak here, just trigger
            ai.trigger_event(message)
            print(f"Notification triggered: {message}")
        else:
            print("Usage: python narrator_ai.py --notify 'message'")
    elif len(sys.argv) > 1 and sys.argv[1] == "--speak":
        # Direct speak mode
        if len(sys.argv) > 2:
            message = " ".join(sys.argv[2:])
            ai = NarratorAI(auto_speak=True)
            ai.speak(message)
        else:
            print("Usage: python narrator_ai.py --speak 'message'")
    else:
        # Test/Demo mode
        ai = NarratorAI(auto_speak=True)
        print(f"--- Brain System Active ---")
        print(f"Context: {ai._get_system_context()}")
        
        # Sync IN from server
        ai.sync_profile('pull')
        
        print(f"Testing generation...")
        sentence = ai.get_sentence('general', 'Testing brain function')
        print(f"Output: {sentence}")
        
        # Sync OUT to server
        ai.sync_profile('push')


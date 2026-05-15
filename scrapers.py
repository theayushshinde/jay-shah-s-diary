import requests
from bs4 import BeautifulSoup
import re
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}


def get_live_ipl_match() -> dict:
    """Auto-detects the current live IPL match from Cricbuzz."""
    try:
        res = requests.get("https://www.cricbuzz.com/cricket-match/live-scores", headers=HEADERS)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, 'html.parser')
        all_links = soup.find_all('a', href=True)

        for link in all_links:
            href = link.get('href', '')
            link_text = link.get_text(strip=True)
            if '/live-cricket-scores/' in href and ('indian-premier-league' in href or 'ipl' in href.lower()):
                if 'LIVE' in link_text:
                    m = re.search(r'/live-cricket-scores/(\d+)/', href)
                    if m:
                        full_url = f"https://www.cricbuzz.com{href}" if not href.startswith('http') else href
                        return {'match_id': m.group(1), 'match_url': full_url, 'match_summary': link_text}

        # Fallback: any IPL link
        for link in all_links:
            href = link.get('href', '')
            if '/live-cricket-scores/' in href and ('indian-premier-league' in href or 'ipl' in href.lower()):
                m = re.search(r'/live-cricket-scores/(\d+)/', href)
                if m:
                    full_url = f"https://www.cricbuzz.com{href}" if not href.startswith('http') else href
                    return {'match_id': m.group(1), 'match_url': full_url, 'match_summary': link.get_text(strip=True)}
        return {}
    except Exception as e:
        logger.error(f"Failed to find live IPL match: {e}")
        return {}


def get_squads_and_playing_11(match_id: str) -> str:
    """
    Scrapes the SQUADS page which clearly separates teams and marks Playing XI vs Bench.
    Returns a structured string with Team A Playing XI, Team B Playing XI, and Bench players.
    """
    try:
        url = f"https://www.cricbuzz.com/cricket-match-squads/{match_id}"
        res = requests.get(url, headers=HEADERS)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, 'html.parser')

        # Use ||| as separator to get clean alternating name/role tokens
        text = soup.get_text(separator='|||', strip=True)
        parts = [p.strip() for p in text.split('|||') if p.strip()]

        roles = {'Batting Allrounder', 'Bowling Allrounder', 'WK-Batter', 'Batter', 'Bowler'}
        captain_tags = {'(C)', '(WK)', '(C & WK)'}

        playing_xi = []
        bench = []
        current_section = None

        i = 0
        while i < len(parts):
            token = parts[i]
            token_lower = token.lower()

            if token_lower == 'playing xi':
                current_section = 'playing_xi'
                i += 1
                continue
            elif token_lower in ('substitutes', 'bench'):
                current_section = 'bench'
                i += 1
                continue
            elif token_lower == 'support staff':
                current_section = None  # Stop collecting
                i += 1
                continue

            if current_section in ('playing_xi', 'bench'):
                # Check if current token is a player name (not a role, not a captain tag)
                if token not in roles and token not in captain_tags and len(token) > 2:
                    # Validate it looks like a name (not nav junk)
                    skip = ['live', 'score', 'match', 'ipl', 'news', 'video', 'ranking',
                            'schedule', 'archive', 'series', 'team', 'more', 'menu',
                            'cricket', 'premier', 'league', 'county', 'pakistan', 'bangladesh',
                            'zimbabwe', 'qualifier', 'featured', 'latest', 'android', 'ios',
                            'facebook', 'twitter', 'youtube', 'stadium', 'preview', 'info',
                            'squads', 'points table', 'overs', 'graphs', 'highlights',
                            'full commentary', 'opt to', 'all', 'today', 'international',
                            'domestic', 'women', 'bharat ratna', 'head coach', 'assistant',
                            'bowling coach', 'batting coach', 'fielding coach', 'strategic',
                            'spin bowling', 'nepal', 'philippines', 'south korea', 'japan',
                            'indonesia', 'vanuatu', 'samoa', 'cyprus', 'france', 'guernsey',
                            'sweden', 'jersey', 'switzerland', 'austria', 'malta',
                            'scorecard', 'hampshire', 'nottinghamshire', 'glamorgan',
                            'warwickshire', 'yorkshire', 'surrey', 'somerset', 'sussex',
                            'kent', 'durham', 'middlesex', 'derbyshire', 'worcestershire',
                            'lancashire', 'gloucestershire', 'northamptonshire',
                            'leicestershire', 'essex', 'tri series', 'unofficial']
                    if not any(s in token_lower for s in skip):
                        # Look ahead: next token should be a role or captain tag
                        next_tokens = parts[i+1:i+3] if i+1 < len(parts) else []
                        is_player = any(t in roles or t in captain_tags for t in next_tokens)
                        if is_player:
                            if current_section == 'playing_xi':
                                playing_xi.append(token)
                            else:
                                bench.append(token)
            i += 1

        # Extract team names from the title
        title_tag = soup.find('title')
        title_text = title_tag.get_text() if title_tag else ""
        team_a = "Team A"
        team_b = "Team B"
        title_match = re.search(r'([\w\s]+?)\s+vs\s+([\w\s]+?),', title_text)
        if title_match:
            team_a = title_match.group(1).strip()
            team_b = title_match.group(2).strip()

        # Split playing XI into two teams (11 each)
        if len(playing_xi) >= 22:
            team_a_xi = playing_xi[:11]
            team_b_xi = playing_xi[11:22]
        elif len(playing_xi) > 11:
            mid = len(playing_xi) // 2
            team_a_xi = playing_xi[:mid]
            team_b_xi = playing_xi[mid:]
        else:
            team_a_xi = playing_xi
            team_b_xi = []

        result = f"""
=== {team_a.upper()} - PLAYING 11 ===
{', '.join(team_a_xi)}

=== {team_b.upper()} - PLAYING 11 ===
{', '.join(team_b_xi)}

=== BENCH (NOT PLAYING TODAY - can only appear as a comedic twist) ===
{', '.join(bench)}

CRITICAL: {team_a.upper()} players bowl to {team_b.upper()} batsmen and vice versa.
Players on the BENCH are NOT on the field. They CANNOT bat, bowl, or take catches.
"""
        return result

    except Exception as e:
        logger.error(f"Error fetching squads: {e}")
        return f"Error fetching squads: {str(e)}"


def _extract_player_name(text: str) -> str:
    """
    Extracts a clean player name from Cricbuzz's squads page text.
    Input examples:
        "Mitchell MarshBatting Allrounder"
        "Rishabh Pant(C & WK)WK-Batter"
        "Sanju Samson(WK)WK-Batter"
    """
    if not text or len(text) < 3:
        return ""

    # Skip navigation/junk lines
    skip_keywords = ['android', 'ios', 'facebook', 'twitter', 'youtube', 'cricbuzz',
                     'careers', 'advertise', 'privacy', 'more', 'schedule', 'archives',
                     'news', 'series', 'teams', 'videos', 'rankings', 'matches',
                     'live scores', 'scorecard', 'points table', 'overs', 'graphs',
                     'highlights', 'full commentary', 'info', 'live', 'squads',
                     'indian premier league', 'county', 'qualifier', 'preview',
                     'match', 'pakistan', 'bangladesh', 'zimbabwe', 'sri lanka',
                     'new zealand', 'england', 'icc', 'bharat ratna', 'stadium',
                     'pre-match', 'head coach', 'assistant', 'bowling coach',
                     'batting coach', 'fielding coach', 'strategic advisor', 'spin bowling',
                     '•', 'featured', 'latest']

    text_lower = text.lower()
    for kw in skip_keywords:
        if kw in text_lower:
            return ""

    # Try to split at role keywords
    roles = ['Batting Allrounder', 'Bowling Allrounder', 'WK-Batter', 'Batter', 'Bowler',
             'Batting allrounder', 'Bowling allrounder', 'WK-batter']
    for role in roles:
        if role in text:
            name = text.split(role)[0].strip()
            # Clean up (C), (WK), (C & WK) from name
            name = re.sub(r'\(.*?\)', '', name).strip()
            if name and len(name) > 2:
                return name

    return ""


def get_live_score_and_commentary(match_id: str) -> str:
    """
    Scrapes the LIVE SCORES page which has actual ball-by-ball commentary,
    current score, current over, current run rate, and recent dismissals.
    """
    try:
        url = f"https://www.cricbuzz.com/live-cricket-scores/{match_id}"
        res = requests.get(url, headers=HEADERS)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, 'html.parser')
        text = soup.get_text(separator='|||', strip=True)
        parts = [p.strip() for p in text.split('|||') if p.strip()]

        score_info = []
        commentary_lines = []
        
        for p in parts:
            # Capture score patterns like "69-3", "139-5 (16.2)"
            if re.search(r'^\d+-\d+$', p):
                score_info.append(f"SCORE: {p}")
            # Capture CRR (current run rate)
            elif p.startswith('CRR'):
                score_info.append(p)
            # Capture over info  
            elif re.search(r'^\d+\.\d+ ov', p):
                score_info.append(f"AT OVER: {p}")
            # Capture dismissal info like "Urvil Patel c Mitchell Marsh b Akash Singh 6(7) - 52/3 in 7.2 ov."
            elif re.search(r'\d+/\d+ in \d+\.\d+ ov', p):
                score_info.append(f"WICKET: {p}")
            # Capture ball-by-ball commentary (contains " to " between bowler and batsman)
            elif ' to ' in p and re.search(r'(run|wicket|six|four|wide|no ball|out|dot)', p.lower()) and len(p) > 25:
                commentary_lines.append(p)
            # Capture "opt to bowl/bat" for toss info
            elif 'opt to' in p.lower() and ('bowl' in p.lower() or 'bat' in p.lower()):
                score_info.append(f"TOSS: {p}")
            # Capture "Last 5 overs" stats
            elif 'last' in p.lower() and 'over' in p.lower():
                score_info.append(p)
            # Capture over summary markers
            elif p == 'Over' or re.search(r'^\d+-\d+-\d+-\d+$', p):
                pass  # Skip these markers

        # Extract the current over number from the commentary
        current_over = "unknown"
        if commentary_lines:
            # The first commentary line is the most recent ball
            first_line = commentary_lines[0]
            # Bowler info sometimes has over count like "Mayank Yadav [1.0-0-14-0]"
            over_match = re.search(r'\[(\d+\.\d+)-', first_line)
            if over_match:
                current_over = over_match.group(1)
        
        # Also try to find the over from score info
        for info in score_info:
            ov_match = re.search(r'in (\d+\.\d+) ov', info)
            if ov_match:
                current_over = ov_match.group(1)

        result = f"""
=== CURRENT MATCH STATUS ===
{chr(10).join(score_info[:10])}

=== CURRENT OVER: {current_over} ===

=== RECENT BALL-BY-BALL COMMENTARY (Most recent first) ===
{chr(10).join(commentary_lines[:15])}
"""
        return result

    except Exception as e:
        logger.error(f"Error fetching live score: {e}")
        return f"Error: {e}"


def get_cricbuzz_commentary(url: str = "") -> str:
    """
    Main entry point. Auto-detects live IPL match.
    Returns structured data with TEAM-SEPARATED playing 11s.
    """
    match_id = None
    match_summary = ""

    if url:
        id_match = re.search(r'/(\d{5,})/', url)
        if id_match:
            match_id = id_match.group(1)
            match_summary = f"User provided URL: {url}"
        else:
            return f"Could not extract match ID from URL: {url}"
    else:
        live_match = get_live_ipl_match()
        if not live_match:
            return "No live IPL match found. Jay Shah is napping."
        match_id = live_match['match_id']
        match_summary = f"Auto-detected: {live_match['match_summary']}"
        logger.info(f"Found live match: {match_summary} (ID: {match_id})")

    # Get BOTH squads page (team-separated playing 11) and live score data
    squads_data = get_squads_and_playing_11(match_id)
    live_data = get_live_score_and_commentary(match_id)

    combined = f"""
=== LIVE MATCH ===
{match_summary}

{squads_data}

{live_data}

RULES FOR THE AI:
1. Team A's players can ONLY bat or field for Team A. They CANNOT bowl to their own teammates.
2. Team B's players can ONLY bat or field for Team B. They CANNOT bowl to their own teammates.
3. When Team A is BATTING, Team B players are BOWLING and FIELDING.
4. Players on the BENCH are NOT playing today. They cannot appear in the script at all (except as a comedic twist).
5. Do NOT invent any player names. Use ONLY the names listed above.
6. The script MUST continue from the CURRENT OVER shown above. If the current over is 12, script overs 13-16.
"""
    return combined


def get_fan_drama(subreddit_url: str = None) -> str:
    """
    Scrapes live Reddit drama from r/Cricket match threads.
    Auto-finds the most active IPL match thread.
    """
    try:
        headers = {'User-Agent': 'ScriptwriterBot/1.0 (by ayush)'}

        if not subreddit_url:
            search_url = "https://www.reddit.com/r/Cricket/search.json?q=Match+Thread&sort=new&restrict_sr=on&t=day"
            res = requests.get(search_url, headers=headers)
            res.raise_for_status()
            data = res.json()
            threads = data.get('data', {}).get('children', [])

            if not threads:
                return "No match threads found today."

            # Find the IPL thread with most comments
            best_thread = None
            best_comments = 0
            for t in threads:
                title = t['data'].get('title', '').lower()
                num = t['data'].get('num_comments', 0)
                ipl_keywords = ['ipl', 'indian premier league', 'super kings', 'mumbai indians',
                                'royal challengers', 'kolkata', 'rajasthan', 'delhi',
                                'punjab', 'sunrisers', 'lucknow', 'gujarat', 'titans']
                if any(kw in title for kw in ipl_keywords):
                    if num > best_comments:
                        best_comments = num
                        best_thread = t
                elif not best_thread and num > best_comments:
                    best_comments = num
                    best_thread = t

            if not best_thread:
                best_thread = threads[0]

            thread_url = best_thread['data']['url']
            thread_title = best_thread['data'].get('title', '')
            logger.info(f"Found Reddit thread: {thread_title} ({best_comments} comments)")
            json_url = f"{thread_url}.json?sort=new&limit=50"
        else:
            subreddit_url = subreddit_url.rstrip('/')
            json_url = f"{subreddit_url}.json?sort=new&limit=50" if not subreddit_url.endswith('.json') else subreddit_url

        res = requests.get(json_url, headers=headers)
        res.raise_for_status()
        data = res.json()

        if len(data) < 2:
            return "No comments found."

        comments_data = data[1].get('data', {}).get('children', [])
        drama_comments = []
        for comment in comments_data[:50]:
            if comment['kind'] == 't1':
                text = comment['data'].get('body', '').strip()
                if text and len(text) > 10 and text != '[deleted]' and not text.startswith('http'):
                    drama_comments.append(f"- {text}")

        return '\n'.join(drama_comments) if drama_comments else "Reddit is suspiciously quiet. Jay Shah silenced them."

    except Exception as e:
        logger.error(f"Error fetching Reddit drama: {e}")
        return f"Error: {str(e)}"


if __name__ == "__main__":
    print("=== Testing ===")
    context = get_cricbuzz_commentary()
    print(context[:2000])
    print("\n=== Reddit Drama ===")
    drama = get_fan_drama()
    print(drama[:500])

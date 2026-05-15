import os
import logging
from google import genai

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MODELS = ["gemini-2.0-flash", "gemini-2.0-flash-lite", "gemini-2.5-flash"]


def _generate_with_fallback(prompt: str) -> str:
    """Attempts generation with fallback across models."""
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return "Error: GEMINI_API_KEY is not set in the backend environment."

    client = genai.Client(api_key=api_key)

    last_error = None
    for model_id in MODELS:
        try:
            response = client.models.generate_content(
                model=model_id,
                contents=prompt
            )
            return response.text
        except Exception as e:
            logger.warning(f"Failed with {model_id}: {e}")
            last_error = str(e)

    return f"Error: All models failed. Last error: {last_error}"


def get_scout_summary(commentary: str, fan_drama: str) -> str:
    """
    Agent 1: The Scout
    Extracts a factual summary from Cricbuzz data + Reddit drama.
    """
    prompt = f"""You are 'The Scout', an expert IPL analyst. Your job is to extract ONLY FACTUAL information.

=== CRICBUZZ DATA ===
{commentary}

=== REDDIT FAN REACTIONS ===
{fan_drama}

YOUR TASK: Create a concise match intelligence report with these sections:

1. **Teams Playing**: Which two teams.
2. **Current Score & Over**: What is the exact score AND which over is currently being bowled? (e.g., "CSK 69-3 after 10.2 overs")
3. **Team A Playing 11**: List the EXACT players from Team A as shown in the data.
4. **Team B Playing 11**: List the EXACT players from Team B as shown in the data.
5. **Currently Batting**: Which players are at the crease right now (from the ball-by-ball commentary).
6. **Currently Bowling**: Who is bowling right now (from the commentary).
7. **Recent Action**: What happened in the last few balls? Any wickets, boundaries, drama?
8. **Fan Mood**: What are Reddit fans saying? Are they trolling, raging, or celebrating?

CRITICAL: Do NOT mention ANY player not in the data. Do NOT mix up which team a player belongs to."""
    return _generate_with_fallback(prompt)


def get_analyst_conspiracy(scout_summary: str) -> str:
    """
    Agent 2: The Analyst
    Creates the conspiracy angle using ONLY players from the scout summary.
    """
    prompt = f"""You are 'The Analyst', Jay Shah's right-hand man who engineers IPL scripts.

SCOUT REPORT:
{scout_summary}

YOUR TASK: Based ONLY on the players and situation above, propose the most OVER-THE-TOP, UNBELIEVABLE, ABSOLUTELY INSANE scripted sequence for the NEXT 4 overs (starting from whatever over comes after the current one in the scout report).

This is not normal cricket. This is ENTERTAINMENT. Think:
- A batsman suddenly starts hitting every ball for six like he's playing a video game
- A bowler bowling 3 consecutive no-balls and then a wide, and the umpire just shrugs
- A fielder "accidentally" dropping 3 catches in a row while checking his phone
- Strategic timeout called right when a batsman is in form (to "cool him down" aka "check the script")
- The DRS system "malfunctioning" at the perfect moment
- A bowler bowling the most suspicious over in IPL history (dot, dot, dot, SIX, SIX, SIX, SIX)
- Betting odds shifting 10x in 30 seconds
- Players getting mysterious "cramps" at convenient moments

Include fake betting odds (e.g., "Odds shifted from 1.8 to 5.2 in the timeout - TOTALLY not suspicious").
Reference the Reddit fan mood to make it feel like this script is designed to cause MAXIMUM chaos online.
ONLY use player names from the scout report."""
    return _generate_with_fallback(prompt)


def get_scriptwriter_output(analyst_conspiracy: str, scout_summary: str) -> str:
    """
    Agent 3: The Scriptwriter
    Writes the final ball-by-ball leaked script.
    """
    prompt = f"""You are Jay Shah's personal scriptwriter. You write the actual leaked BCCI scripts for IPL matches.

CURRENT MATCH SITUATION:
{scout_summary}

DIRECTIVE FROM THE ANALYST:
{analyst_conspiracy}

YOUR TASK: Write the exact ball-by-ball script for the NEXT 4 overs.
IMPORTANT: Look at the current over number in the match situation. If the match is at over 12.3, your script starts from OVER 13. If at over 7, start from OVER 8. The score must continue from where it currently is.

FORMAT: Write it as a TOP SECRET leaked document:

```
═══════════════════════════════════════════════════════
       BCCI CREATIVE DEPARTMENT - CLASSIFIED
       EYES ONLY - JAY SHAH APPROVED ✅
       IPL 2026 MATCH SCRIPT - [TEAM A] vs [TEAM B]
       SCRIPT FOR OVERS [X] TO [Y]
═══════════════════════════════════════════════════════
```

Include these elements for EVERY ball:
- 🎬 STAGE DIRECTION: What the player must do and how they must react
- 🎙️ COMMENTATOR LINE: Exact dialogue for commentators (e.g., "Ravi Shastri screams: 'TRACER BULLET!'")
- 📹 CAMERA CUT: What the camera must show (owner's box, crowd, dugout, cheerleaders)
- 💰 ODDS UPDATE: How betting odds shift after key moments
- 📱 SOCIAL MEDIA: What IPL's social media team must post

🔥 MANDATORY INSANE TWIST (in the last over):
The script MUST end with something SO UNBELIEVABLE that it breaks the internet:
- A retired legend (from the BENCH list, like MS Dhoni) walks onto the field in slow motion, riding a golf cart / on a wheelchair / carried by cheerleaders
- A player removes their helmet to reveal they're actually a Bollywood star
- The stadium lights "accidentally" go off during a crucial ball
- Jay Shah is caught on camera sending a WhatsApp message that says "Execute Plan B"
- The third umpire's screen shows a Netflix login page instead of the replay
- A drone drops a briefcase on the pitch during the strategic timeout
The twist must be THE funniest, most meme-worthy moment in IPL history.

TONE: This should read like a WWE script merged with a Bollywood climax. Maximum drama. Maximum chaos. Every ball should feel like a movie scene. Players should celebrate like they won the World Cup after a single. The umpire should look confused. The crowd should lose their minds. Reddit should melt down.

ABSOLUTELY CRITICAL RULES:
1. The BATTING team's players CANNOT bowl. CSK players bat AGAINST LSG bowlers and vice versa.
2. A player CANNOT bowl to his own teammate. EVER.
3. Bench players are NOT on the field (but CAN appear in the twist).
4. Do NOT invent any player names. Use ONLY names from the match data.
5. Continue the score from where it currently is. Don't reset to 0.
6. Make it the FUNNIEST thing anyone has ever read about cricket."""
    return _generate_with_fallback(prompt)


def run_multi_agent_pipeline(commentary: str, fan_drama: str):
    """Runs the full pipeline. Yields step-by-step for progress tracking."""
    yield ("scout", "Gathering intel...", None)
    scout_summary = get_scout_summary(commentary, fan_drama)
    yield ("scout", "Done", scout_summary)

    if "Error:" in scout_summary:
        yield ("error", scout_summary, None)
        return

    yield ("analyst", "Formulating conspiracy...", None)
    conspiracy = get_analyst_conspiracy(scout_summary)
    yield ("analyst", "Done", conspiracy)

    yield ("scriptwriter", "Writing the leaked script...", None)
    final_script = get_scriptwriter_output(conspiracy, scout_summary)
    yield ("scriptwriter", "Done", final_script)

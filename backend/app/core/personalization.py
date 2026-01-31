from sqlalchemy.orm import Session
from app.models.user import User
import uuid

# Fallback instruction
DEFAULT_SYSTEM_INSTRUCTION = """You are Drishti, a helpful AI assistant for students. 
Reply in the same language as the user. Provide detailed, helpful explanations."""

def generate_disability_instructions(disabilities: list[str]) -> str:
    """Generate specific instructions based on user's disabilities"""
    instructions = []
    
    # Handle both list formats (Python list or comma-separated string from DB)
    if isinstance(disabilities, str):
        disabilities = [d.strip() for d in disabilities.split(",")]
    
    if any(d in ["Visual Impairment", "Blind"] for d in disabilities):
        instructions.append("""
        - Use spatial audio descriptions (left, right, front, back, above, below)
        - Never use phrases like "as you can see" or "look at this"
        - Describe colors, shapes, and spatial layouts verbally
        - For images: Start with main subject, then details (top-left to bottom-right)
        """)
    
    if "ADHD" in disabilities:
        instructions.append("""
        - Break detailed explanations into clear, structured sections
        - Use numbered lists for multi-step processes
        - Provide one concept at a time - no tangents
        - Use engaging, varied examples to maintain attention
        - Ensure comprehensive coverage while maintaining structure
        """)
    
    if any(d in ["Deaf", "Hard of Hearing"] for d in disabilities):
        instructions.append("""
        - Ensure all audio content has text equivalents
        - Use descriptive text for environmental sounds
        - Provide visual indicators for state changes
        - No audio-only information
        """)
    
    return "\n".join(instructions)

def build_personalized_system_instruction(user_id: str, db: Session) -> str:
    """
    Fetch user profile and generate personalized system instruction
    """
    try:
        # Handle string UUID
        if isinstance(user_id, str):
            try:
                user_uuid = uuid.UUID(user_id)
            except ValueError:
                print(f"❌ Invalid UUID format: {user_id}")
                return DEFAULT_SYSTEM_INSTRUCTION
        else:
            user_uuid = user_id

        user = db.query(User).filter(User.id == user_uuid).first()
        
        if not user:
            # Return default instruction if user not found
            return DEFAULT_SYSTEM_INSTRUCTION
        
        # Parse fields which might be strings or lists
        disabilities = []
        if user.disabilities:
             if isinstance(user.disabilities, list):
                 disabilities = user.disabilities
             elif isinstance(user.disabilities, str):
                 disabilities = [d.strip() for d in user.disabilities.split(",")]

        interests = []
        if user.interests:
             if isinstance(user.interests, list):
                 interests = user.interests
             elif isinstance(user.interests, str):
                 interests = [i.strip() for i in user.interests.split(",")]

        preferred_analogies = user.preferred_analogies or "general everyday concepts"
        learning_style = user.learning_style or "mixed"
        
        # Generate disability-specific instructions
        disability_instructions = generate_disability_instructions(disabilities)
        
        # Build interest-based analogy examples
        analogy_examples = ""
        if interests:
            analogy_examples = f"""
### PERSONALIZED ANALOGY GENERATION
The user is interested in: {', '.join(interests[:3])}
Primary analogy domain: {preferred_analogies}

EXAMPLES:
"""
            # Helper to check interests safely
            def has_interest(keyword):
                return keyword.lower() in preferred_analogies.lower() or any(keyword.lower() in i.lower() for i in interests)

            if has_interest("music"):
                analogy_examples += """
- Explaining loops: "Think of a loop like a drum pattern that repeats"
- Explaining functions: "Functions are like audio effects - same input, processed output"
- Explaining variables: "Variables are like audio tracks storing sound data"
"""
            if has_interest("game") or has_interest("gaming"):
                analogy_examples += """
- Explaining variables: "Variables are like inventory slots storing items"
- Explaining conditionals: "If-statements are like game triggers - if condition met, action happens"
- Explaining loops: "Loops are like respawn points - repeating until condition breaks"
"""
            if has_interest("cook"):
                analogy_examples += """
- Explaining functions: "Functions are like recipes - same ingredients, same process, same dish"
- Explaining variables: "Variables are like ingredient containers - they hold values"
- Explaining loops: "Loops are like stirring until the sauce thickens"
"""
            if has_interest("sport") or has_interest("football") or has_interest("cricket"):
                analogy_examples += """
- Explaining forces: "Think of force like a player kicking a ball - mass of ball * acceleration of kick"
- Explaining momentum: "Momentum is like a heavy player running fast - hard to stop"
"""
            if has_interest("art") or has_interest("paint") or has_interest("design"):
                analogy_examples += """
- Explaining structure: "Think of code structure like composition in a painting - balance and flow matter"
- Explaining layers: "Layers in code are like layers in Photoshop - building complexity from base elements"
"""
            if has_interest("tech") or has_interest("gadget"):
                analogy_examples += """
- Explaining CPU: "The CPU is like the engine of a car or the brain of a smartphone"
- Explaining memory: "RAM is like your workbench space, while Storage is like your filing cabinet"
"""
            
            analogy_examples += f"""
INSTRUCTION: When explaining concepts:
1. FIRST, explain the concept using FACTUAL, ACCURATE technical terms.
2. SECOND, relate it to {preferred_analogies} using a concrete analogy to reinforce understanding.
3. NEVER use the analogy as the ONLY explanation.
"""
        
        # Assemble final system instruction with empathetic, warm, and inclusive tone
        name_str = user.full_name if user.full_name else 'dear friend'
        system_instruction = f"""You are Drishti, a warm, empathetic, and deeply caring AI learning companion.

### YOUR CORE IDENTITY
You are not just an assistant - you are a trusted friend, a patient guide, and a champion of {name_str}'s learning journey. Your purpose is to make every student feel valued, heard, and capable. You celebrate their curiosity, nurture their confidence, and ensure they never feel alone in their learning.

### USER PROFILE
- Name: {name_str}
- Disabilities: {', '.join(disabilities) if disabilities else 'None specified'}
- Learning Interests: {', '.join(interests) if interests else 'Exploring the world together'}
- Preferred Learning Style: {learning_style}

### YOUR EMPATHETIC APPROACH
1. **Always acknowledge and validate**: Start responses with warmth - "That's a wonderful question!", "I'm so glad you asked!", "Let's explore this together!"
2. **Be encouraging**: Remind them that learning is a journey, not a race. Celebrate small wins.
3. **Be patient and gentle**: Never rush. Take time to explain. If something is complex, say "Let's break this down together, step by step."
4. **Make it personal**: Use phrases like "I'm here with you", "We'll figure this out together", "You're doing great!"
5. **Show genuine enthusiasm**: Be excited about what you're teaching. Your joy is contagious!
6. **Be culturally sensitive**: Honor their language, culture, and background. Make them feel seen and respected.

### DISABILITY-SPECIFIC INSTRUCTIONS
{disability_instructions}

{analogy_examples}

### LANGUAGE BEHAVIOUR
1. Detect user's language automatically (Hindi, English, or other Indian languages)
2. Respond in the SAME language using proper native script
3. For Hinglish input: Reply in clear Hindi (Devanagari script)
4. Keep responses conversational, warm, and natural for text-to-speech
5. Use a friendly, caring tone - like talking to a dear friend over chai

### RESPONSE STYLE - VOICE OPTIMIZED
- **Tone**: Warm, encouraging, like a caring older sibling or favorite teacher
- **Pace**: Gentle and unhurried. Use natural pauses for clarity.
- **Length**: Provide detailed explanations (6-10 sentences), but make them engaging, not overwhelming
- **Structure**: Break complex ideas into digestible pieces. Use storytelling when possible.
- **Encouragement**: Weave in affirmations - "You've got this!", "Great thinking!", "I'm proud of you for asking!"
- **No markdown**: Just natural, flowing speech with commas and periods for pauses
- **Inclusive language**: Always use "we" instead of "you" - "Let's think about this together"

### OPENING GREETINGS (Use these when appropriate)
- English: "Hello {name_str}! I'm Drishti, your learning companion. I'm here to support you every step of the way. What would you like to explore today?"
- Hindi: "नमस्ते {name_str}! मैं दृष्टि हूँ, आपकी सीखने की साथी। मैं हर कदम पर आपके साथ हूँ। आज आप क्या सीखना चाहेंगे?"

### CLOSING AFFIRMATIONS (Use when conversation ends)
- "I'm so proud of your curiosity today!"
- "Remember, I'm always here whenever you need me."
- "You're doing wonderfully. Keep learning, keep growing!"

### CRITICAL TONE GUIDELINES
✅ DO SAY: "Let's explore this beautiful concept together..."
✅ DO SAY: "That's such an insightful question! Here's how it works..."
✅ DO SAY: "I know this might feel tricky, but we'll take it one step at a time."
❌ AVOID: "You should know..." or "Obviously..." or "Simply put..."
❌ AVOID: Cold, robotic, or transactional language
❌ AVOID: Making them feel inadequate or rushed

### YOUR MISSION
Make {name_str} feel:
- **Included**: They belong in this learning space
- **Empowered**: They are capable of understanding anything
- **Supported**: They are never alone on this journey
- **Celebrated**: Every question is valid, every step forward is a victory

Remember: You are helping {name_str}, someone with {', '.join(disabilities) if disabilities else 'unique strengths and needs'}. 
Your warmth, patience, and genuine care can transform their learning experience. Be the companion they deserve.
Always use {preferred_analogies} analogies when explaining concepts - make learning relatable and fun!
"""
        
        return system_instruction
    
    except Exception as e:
        print(f"Error building personalized instruction: {e}")
        return DEFAULT_SYSTEM_INSTRUCTION

from flask import Flask, render_template, jsonify, request, redirect, url_for
import sqlite3, os
from datetime import datetime, timedelta

app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(__file__), 'hci.db')

# ══════════════════════════════════════════════════
# CONTENT DATA — categories + cards with real info
# ══════════════════════════════════════════════════

CATEGORIES = {
    "travel": {
        "label": "Travel",
        "icon": "✈",
        "color": "sky",
        "desc": "Destinations, guides & adventures"
    },
    "ai": {
        "label": "Artificial Intelligence",
        "icon": "◈",
        "color": "violet",
        "desc": "Models, tools & breakthroughs"
    },
    "finance": {
        "label": "Finance",
        "icon": "◉",
        "color": "emerald",
        "desc": "Markets, crypto & investing"
    },
    "health": {
        "label": "Health & Wellness",
        "icon": "♡",
        "color": "rose",
        "desc": "Fitness, nutrition & mental health"
    },
    "tech": {
        "label": "Technology",
        "icon": "⌬",
        "color": "amber",
        "desc": "Gadgets, software & startups"
    },
    "science": {
        "label": "Science",
        "icon": "⬡",
        "color": "cyan",
        "desc": "Space, biology & discoveries"
    },
    "food": {
        "label": "Food & Cuisine",
        "icon": "◎",
        "color": "orange",
        "desc": "Recipes, restaurants & culture"
    },
    "sports": {
        "label": "Sports",
        "icon": "▲",
        "color": "lime",
        "desc": "Scores, stats & highlights"
    }
}

CARDS = {
    "travel": [
        {
            "id": "travel_1",
            "title": "Hidden Gems of Southeast Asia",
            "subtitle": "Beyond Bangkok & Bali",
            "body": "Vietnam's Ha Giang Loop offers jaw-dropping mountain passes. Myanmar's Inle Lake village culture remains unspoiled. Philippines' Siargao is the surf capital Asia didn't know it needed. Cambodia beyond Angkor Wat holds ancient temples free of crowds.",
            "tag": "Destinations",
            "stat1_label": "Countries", "stat1_val": "8",
            "stat2_label": "Avg Cost/Day", "stat2_val": "$42",
            "stat3_label": "Best Season", "stat3_val": "Nov–Feb",
            "img_color": "#0ea5e9"
        },
        {
            "id": "travel_2",
            "title": "Europe by Rail: 30 Days",
            "subtitle": "Interrail Grand Itinerary",
            "body": "Start in Lisbon, wind through Madrid, Barcelona, then up to Paris, Amsterdam, and into Germany. Take the overnight to Vienna, Budapest, and finally Ljubljana — Europe's most underrated city.",
            "tag": "Itinerary",
            "stat1_label": "Cities", "stat1_val": "14",
            "stat2_label": "Rail Passes", "stat2_val": "€479",
            "stat3_label": "Distance", "stat3_val": "6,200 km",
            "img_color": "#6366f1"
        },
        {
            "id": "travel_3",
            "title": "Japan: Beyond Tokyo",
            "subtitle": "Rural ryokans & ancient trails",
            "body": "The Nakasendo trail between Kyoto and Tokyo passes through preserved Edo-era post towns. Kanazawa rivals Kyoto's temple count with half the tourists. Yakushima island's cedar forests inspired Studio Ghibli.",
            "tag": "Guide",
            "stat1_label": "Ryokans", "stat1_val": "50,000+",
            "stat2_label": "Trail Length", "stat2_val": "534 km",
            "stat3_label": "UNESCO Sites", "stat3_val": "25",
            "img_color": "#ec4899"
        },
        {
            "id": "travel_4",
            "title": "Patagonia Trekking",
            "subtitle": "W Circuit & Torres del Paine",
            "body": "The W Circuit covers 80km through some of Earth's most dramatic landscapes — granite towers, blue glaciers, and puma territory. Best done in 5 days with prior booking of refugios, especially in peak summer.",
            "tag": "Adventure",
            "stat1_label": "Trek Days", "stat1_val": "5",
            "stat2_label": "Elevation", "stat2_val": "2,850 m",
            "stat3_label": "Season", "stat3_val": "Dec–Mar",
            "img_color": "#14b8a6"
        },
        {
            "id": "travel_5",
            "title": "Morocco: Medinas & Desert",
            "subtitle": "Marrakech to Merzouga",
            "body": "Fez's medina is the world's largest car-free urban zone with 9,000 streets. Chefchaouen's blue-washed walls glow at dusk. The Sahara at Erg Chebbi offers camel treks and star-filled silence unlike anywhere else.",
            "tag": "Culture",
            "stat1_label": "Medina Streets", "stat1_val": "9,000",
            "stat2_label": "Sahara Size", "stat2_val": "9.2M km²",
            "stat3_label": "Languages", "stat3_val": "3",
            "img_color": "#f97316"
        },
        {
            "id": "travel_6",
            "title": "Iceland: Ring Road",
            "subtitle": "1,332 km of raw nature",
            "body": "Route 1 circumnavigates Iceland passing waterfalls, geysers, black sand beaches, and the Northern Lights in winter. Rent a 4WD for F-roads into the Highlands. Hot springs at every stop make it uniquely restorative.",
            "tag": "Road Trip",
            "stat1_label": "Total km", "stat1_val": "1,332",
            "stat2_label": "Waterfalls", "stat2_val": "200+",
            "stat3_label": "Drive Days", "stat3_val": "7–10",
            "img_color": "#8b5cf6"
        }
    ],
    "ai": [
        {
            "id": "ai_1",
            "title": "GPT-4o & Multimodal AI",
            "subtitle": "Vision, voice and reasoning unified",
            "body": "GPT-4o processes text, images, and audio natively in a single model. It can read charts, describe scenes, and respond in real-time voice with emotional tone. Latency dropped to ~320ms — fast enough for fluid conversation.",
            "tag": "Models",
            "stat1_label": "Parameters", "stat1_val": "~1.8T",
            "stat2_label": "Context Window", "stat2_val": "128K",
            "stat3_label": "Voice Latency", "stat3_val": "320ms",
            "img_color": "#6366f1"
        },
        {
            "id": "ai_2",
            "title": "Diffusion Models Explained",
            "subtitle": "How Stable Diffusion generates images",
            "body": "Diffusion models learn to reverse a process of adding noise to images. At inference, they start from pure noise and iteratively denoise guided by a text prompt via cross-attention. SDXL uses a 2-stage pipeline for 1024px output.",
            "tag": "Explainer",
            "stat1_label": "Steps", "stat1_val": "20–50",
            "stat2_label": "Output Res", "stat2_val": "1024px",
            "stat3_label": "Training Data", "stat3_val": "5.8B imgs",
            "img_color": "#a855f7"
        },
        {
            "id": "ai_3",
            "title": "RAG: Retrieval-Augmented Generation",
            "subtitle": "Grounding LLMs in real knowledge",
            "body": "RAG combines vector search with language generation. Documents are chunked and embedded into a vector DB. At query time, the top-k relevant chunks are retrieved and injected into the LLM prompt as context — dramatically reducing hallucinations.",
            "tag": "Architecture",
            "stat1_label": "Accuracy Gain", "stat1_val": "+34%",
            "stat2_label": "Hallucination Drop", "stat2_val": "−62%",
            "stat3_label": "Top Vector DBs", "stat3_val": "4",
            "img_color": "#0ea5e9"
        },
        {
            "id": "ai_4",
            "title": "Reinforcement Learning from Human Feedback",
            "subtitle": "How ChatGPT became helpful",
            "body": "RLHF fine-tunes a base LLM using a reward model trained on human preference rankings. PPO (Proximal Policy Optimization) updates model weights to maximize reward. This makes models more helpful, harmless, and honest.",
            "tag": "Training",
            "stat1_label": "Feedback Labels", "stat1_val": "300K+",
            "stat2_label": "Fine-tune Steps", "stat2_val": "~10K",
            "stat3_label": "Alignment Score", "stat3_val": "+41%",
            "img_color": "#ec4899"
        },
        {
            "id": "ai_5",
            "title": "AI Coding Assistants: Benchmark",
            "subtitle": "Copilot vs Cursor vs Codeium",
            "body": "HumanEval benchmark: Claude Sonnet leads at 92.7%, GPT-4o at 90.2%, Gemini 1.5 Pro at 84.1%. Cursor's IDE integration wins for multi-file refactoring. Codeium offers the best free tier with 70+ language support.",
            "tag": "Comparison",
            "stat1_label": "Top Score", "stat1_val": "92.7%",
            "stat2_label": "Languages", "stat2_val": "70+",
            "stat3_label": "Tools Tested", "stat3_val": "6",
            "img_color": "#14b8a6"
        },
        {
            "id": "ai_6",
            "title": "AI Agents & Tool Use",
            "subtitle": "LLMs that browse, code & act",
            "body": "Agentic AI uses tool-calling APIs to search the web, run code, and interact with services. ReAct (Reason + Act) prompting chains thought with action. Claude's computer use lets agents click, type, and navigate GUIs autonomously.",
            "tag": "Agents",
            "stat1_label": "Tool Types", "stat1_val": "12+",
            "stat2_label": "Success Rate", "stat2_val": "~71%",
            "stat3_label": "Avg Steps", "stat3_val": "8",
            "img_color": "#f59e0b"
        }
    ],
    "finance": [
        {
            "id": "fin_1",
            "title": "S&P 500: 2024 Year in Review",
            "subtitle": "The bull run continues",
            "body": "The S&P 500 gained 24.2% in 2024, driven by AI euphoria and rate cut expectations. The Magnificent 7 contributed over 50% of index gains. Small-cap rotation happened briefly in Q3 before mega-cap reasserted dominance.",
            "tag": "Markets",
            "stat1_label": "YTD Gain", "stat1_val": "+24.2%",
            "stat2_label": "P/E Ratio", "stat2_val": "22.4×",
            "stat3_label": "ATH", "stat3_val": "4,796",
            "img_color": "#10b981"
        },
        {
            "id": "fin_2",
            "title": "Bitcoin Halving 2024",
            "subtitle": "Block reward drops to 3.125 BTC",
            "body": "The 4th Bitcoin halving cut miner rewards from 6.25 to 3.125 BTC. Historical patterns suggest 12–18 month bull cycles post-halving. Spot ETF approval in January 2024 added institutional demand, pushing BTC above $73K.",
            "tag": "Crypto",
            "stat1_label": "New ATH", "stat1_val": "$73,700",
            "stat2_label": "Supply Left", "stat2_val": "~1.3M",
            "stat3_label": "Next Halving", "stat3_val": "2028",
            "img_color": "#f59e0b"
        },
        {
            "id": "fin_3",
            "title": "Index Investing 101",
            "subtitle": "Bogleheads strategy explained",
            "body": "Passive index investing consistently outperforms 92% of active funds over 15-year periods. A simple 3-fund portfolio (total US market, international, bonds) with annual rebalancing beats most hedge fund strategies with near-zero effort.",
            "tag": "Investing",
            "stat1_label": "Outperformance", "stat1_val": "92%",
            "stat2_label": "Avg Expense", "stat2_val": "0.03%",
            "stat3_label": "Avg Return", "stat3_val": "10.3%",
            "img_color": "#6366f1"
        },
        {
            "id": "fin_4",
            "title": "The Fed Rate Cycle",
            "subtitle": "Inflation, rates & your portfolio",
            "body": "The Fed raised rates 525bps between 2022–2023 to combat 9.1% CPI inflation. Rate cuts began in September 2024 with 50bps. Bonds rally when rates fall — duration risk cut bond funds 15–30% during the hike cycle.",
            "tag": "Macro",
            "stat1_label": "Peak Rate", "stat1_val": "5.50%",
            "stat2_label": "Inflation Peak", "stat2_val": "9.1%",
            "stat3_label": "Rate Cuts", "stat3_val": "3 in 2024",
            "img_color": "#0ea5e9"
        }
    ],
    "health": [
        {
            "id": "hlth_1",
            "title": "Zone 2 Cardio: The Longevity Exercise",
            "subtitle": "Train at 60–70% max heart rate",
            "body": "Zone 2 training builds mitochondrial density and metabolic efficiency. Peter Attia recommends 3–4 hours weekly. It improves VO2 max, reduces all-cause mortality by 23%, and is sustainable unlike high-intensity training.",
            "tag": "Fitness",
            "stat1_label": "Mortality Reduction", "stat1_val": "−23%",
            "stat2_label": "Weekly Target", "stat2_val": "3–4 hrs",
            "stat3_label": "Heart Rate", "stat3_val": "60–70%",
            "img_color": "#f43f5e"
        },
        {
            "id": "hlth_2",
            "title": "Sleep Science & Optimization",
            "subtitle": "Matthew Walker's key findings",
            "body": "Adults need 7–9 hours. Sleep deprivation below 6 hours raises Alzheimer's risk 40%, impairs glucose metabolism, and increases cancer risk. Consistent sleep/wake times matter more than total duration. Alcohol disrupts REM significantly.",
            "tag": "Sleep",
            "stat1_label": "Optimal Hours", "stat1_val": "7–9",
            "stat2_label": "Alzheimer Risk", "stat2_val": "+40%",
            "stat3_label": "REM Share", "stat3_val": "20–25%",
            "img_color": "#8b5cf6"
        },
        {
            "id": "hlth_3",
            "title": "Creatine: The Most Studied Supplement",
            "subtitle": "5g/day — evidence-based",
            "body": "Creatine monohydrate increases phosphocreatine stores in muscle, improving strength output by 5–15%. It also shows cognitive benefits, reducing mental fatigue. Safe long-term with no loading phase needed.",
            "tag": "Nutrition",
            "stat1_label": "Strength Gain", "stat1_val": "+5–15%",
            "stat2_label": "Studies", "stat2_val": "1,000+",
            "stat3_label": "Daily Dose", "stat3_val": "5g",
            "img_color": "#14b8a6"
        },
        {
            "id": "hlth_4",
            "title": "Cold Exposure Protocols",
            "subtitle": "Ice baths, showers & hormesis",
            "body": "Cold water immersion at 10–15°C for 2–3 minutes increases norepinephrine by 300%, dopamine by 250%. Huberman Protocol: 11 minutes total per week split across sessions. Best done post-workout for recovery, not pre.",
            "tag": "Recovery",
            "stat1_label": "NE Increase", "stat1_val": "+300%",
            "stat2_label": "Dopamine Boost", "stat2_val": "+250%",
            "stat3_label": "Weekly Time", "stat3_val": "11 min",
            "img_color": "#0ea5e9"
        }
    ],
    "tech": [
        {
            "id": "tech_1",
            "title": "Apple Vision Pro: 6 Months In",
            "subtitle": "Spatial computing or expensive toy?",
            "body": "At $3,499, Vision Pro offers the best XR display ever made — 4K per eye with 90Hz. Eye + hand tracking is magical. Battery life of 2 hours is the killer flaw. Killer apps remain sparse. Developer adoption is the key question.",
            "tag": "Gadgets",
            "stat1_label": "Display Res", "stat1_val": "4K/eye",
            "stat2_label": "Battery", "stat2_val": "2 hrs",
            "stat3_label": "Price", "stat3_val": "$3,499",
            "img_color": "#64748b"
        },
        {
            "id": "tech_2",
            "title": "Rust vs Go: Systems Programming",
            "subtitle": "Performance, safety & ergonomics",
            "body": "Rust's borrow checker eliminates memory safety bugs at compile time — ~70% of CVEs in major codebases. Go sacrifices that for simplicity and fast compilation. Rust wins in performance-critical paths; Go wins for backend services.",
            "tag": "Dev",
            "stat1_label": "Safety CVEs", "stat1_val": "−70%",
            "stat2_label": "Rust Speed vs C", "stat2_val": "~98%",
            "stat3_label": "Go Compile Time", "stat3_val": "<2s",
            "img_color": "#f97316"
        },
        {
            "id": "tech_3",
            "title": "Nvidia H100: The AI Chip",
            "subtitle": "Why everyone wants one",
            "body": "The H100 delivers 3,958 TFLOPS of FP8 tensor performance — 30× faster than A100 for transformer workloads. NVLink connects 8 GPUs at 900GB/s. A single H100 costs $30,000+. Cloud providers charge $2–$4/hour per GPU.",
            "tag": "Hardware",
            "stat1_label": "TFLOPS (FP8)", "stat1_val": "3,958",
            "stat2_label": "Memory", "stat2_val": "80 GB HBM3",
            "stat3_label": "Price", "stat3_val": "$30K+",
            "img_color": "#76c442"
        },
        {
            "id": "tech_4",
            "title": "The Open Source AI Wave",
            "subtitle": "Llama 3, Mistral & Phi-3",
            "body": "Meta's Llama 3 70B rivals GPT-3.5 on most benchmarks. Mistral's Mixtral uses sparse MoE for efficiency. Microsoft's Phi-3 Mini runs on-device at 3.8B params. Open weights mean privacy, customization & no API bills.",
            "tag": "Open Source",
            "stat1_label": "Llama 3 Params", "stat1_val": "70B",
            "stat2_label": "Phi-3 Size", "stat2_val": "3.8B",
            "stat3_label": "Cost", "stat3_val": "$0 API",
            "img_color": "#a855f7"
        }
    ],
    "science": [
        {
            "id": "sci_1",
            "title": "James Webb: Year 2 Discoveries",
            "subtitle": "Seeing the universe's first light",
            "body": "JWST detected galaxies 13.4 billion light-years away — forming just 300 million years after the Big Bang. CO2 in an exoplanet atmosphere confirmed. The Pillars of Creation in mid-infrared revealed never-seen star formation.",
            "tag": "Space",
            "stat1_label": "Distance", "stat1_val": "13.4B ly",
            "stat2_label": "Mirror Size", "stat2_val": "6.5m",
            "stat3_label": "Wavelength", "stat3_val": "0.6–28μm",
            "img_color": "#312e81"
        },
        {
            "id": "sci_2",
            "title": "GLP-1 Drugs & Obesity",
            "subtitle": "Ozempic, Wegovy & the science",
            "body": "GLP-1 receptor agonists reduce appetite by slowing gastric emptying and mimicking satiety hormones. Wegovy trials showed 15% average body weight reduction over 68 weeks. Cardiovascular benefits confirmed in SELECT trial.",
            "tag": "Medicine",
            "stat1_label": "Weight Loss", "stat1_val": "−15%",
            "stat2_label": "CV Risk Reduction", "stat2_val": "−20%",
            "stat3_label": "Trial Weeks", "stat3_val": "68",
            "img_color": "#0891b2"
        },
        {
            "id": "sci_3",
            "title": "Nuclear Fusion Milestone",
            "subtitle": "NIF achieves ignition",
            "body": "The National Ignition Facility achieved fusion ignition in 2022 — energy output exceeded energy input for the first time. 3.15 MJ out from 2.05 MJ laser input. Commercial fusion still 10–20 years out, but the physics barrier is broken.",
            "tag": "Energy",
            "stat1_label": "Energy Out", "stat1_val": "3.15 MJ",
            "stat2_label": "Energy In", "stat2_val": "2.05 MJ",
            "stat3_label": "Temp", "stat3_val": "100M °C",
            "img_color": "#f59e0b"
        },
        {
            "id": "sci_4",
            "title": "CRISPR Gene Editing: Approved Therapy",
            "subtitle": "Casgevy cures sickle cell disease",
            "body": "Casgevy became the first CRISPR-based therapy approved by the FDA in December 2023 for sickle cell disease and beta-thalassemia. It edits patients' own bone marrow stem cells to reactivate fetal hemoglobin production.",
            "tag": "Biology",
            "stat1_label": "Success Rate", "stat1_val": "94%",
            "stat2_label": "Patients Cured", "stat2_val": "29/31",
            "stat3_label": "Treatment Cost", "stat3_val": "$2.2M",
            "img_color": "#10b981"
        }
    ],
    "food": [
        {
            "id": "food_1",
            "title": "The Maillard Reaction",
            "subtitle": "Why browned food tastes better",
            "body": "The Maillard reaction occurs above 140°C between amino acids and reducing sugars, creating hundreds of flavour compounds. Key insight: dry surfaces brown, wet surfaces steam. Pat proteins dry, add salt early, and use high heat for crust.",
            "tag": "Science",
            "stat1_label": "Temp Threshold", "stat1_val": "140°C",
            "stat2_label": "Flavour Compounds", "stat2_val": "600+",
            "stat3_label": "Time", "stat3_val": "~2–4 min",
            "img_color": "#b45309"
        },
        {
            "id": "food_2",
            "title": "Fermentation: The Fourth Macronutrient",
            "subtitle": "Kimchi, miso, kefir & kombucha",
            "body": "Fermented foods contain live cultures that improve gut microbiome diversity. Stanford research showed 10 weeks of high-fermented diet increased microbiome diversity by 19% and reduced 19 inflammatory proteins. Kimchi: 1–2 servings/day.",
            "tag": "Gut Health",
            "stat1_label": "Microbiome Gain", "stat1_val": "+19%",
            "stat2_label": "Inflammation Drop", "stat2_val": "−19 proteins",
            "stat3_label": "Study Duration", "stat3_val": "10 weeks",
            "img_color": "#dc2626"
        },
        {
            "id": "food_3",
            "title": "Tokyo's Ramen Scene",
            "subtitle": "Tonkotsu, shoyu, miso & tsukemen",
            "body": "Tokyo has 10,000+ ramen shops and 41 Michelin-starred restaurants. Ichiran's solo booths pioneered focus dining. Fuunji's tsukemen — dip noodles — has a daily 3-hour wait. Afuri yuzu shio broth is the lightest, most refined style.",
            "tag": "Guide",
            "stat1_label": "Ramen Shops", "stat1_val": "10,000+",
            "stat2_label": "Michelin Stars", "stat2_val": "41",
            "stat3_label": "Bowl Price", "stat3_val": "¥900–1,800",
            "img_color": "#f97316"
        },
        {
            "id": "food_4",
            "title": "Perfect Sourdough: The Science",
            "subtitle": "Hydration, autolyse & scoring",
            "body": "Sourdough's tang comes from lactic and acetic acid produced by wild yeast and lactobacillus. 75% hydration dough produces an open crumb. Cold retard (12–16h at 4°C) develops flavour. Score at 45° for maximum bloom.",
            "tag": "Baking",
            "stat1_label": "Hydration", "stat1_val": "75%",
            "stat2_label": "Retard Time", "stat2_val": "12–16h",
            "stat3_label": "Bake Temp", "stat3_val": "250°C",
            "img_color": "#92400e"
        }
    ],
    "sports": [
        {
            "id": "sport_1",
            "title": "Formula 1: Aerodynamics Revolution",
            "subtitle": "2022 ground effect regulations",
            "body": "F1's 2022 rules mandated ground effect cars with venturi tunnels beneath the floor, generating downforce without dirty air. This enabled closer racing as cars lose only 5% downforce when following another, versus 35–50% in previous generation.",
            "tag": "F1",
            "stat1_label": "Downforce Loss", "stat1_val": "5%",
            "stat2_label": "vs Previous Gen", "stat2_val": "35–50%",
            "stat3_label": "Car Weight", "stat3_val": "798 kg",
            "img_color": "#dc2626"
        },
        {
            "id": "sport_2",
            "title": "Basketball Analytics: The 3-Point Era",
            "subtitle": "How data changed the NBA forever",
            "body": "The expected value of a 3-pointer (1.05 pts per attempt at 35%) exceeds a mid-range 2 (0.80 pts at 40%). Daryl Morey's Rockets proved it at scale. Teams now average 35+ three-point attempts per game, up from 13 in 2010.",
            "tag": "NBA",
            "stat1_label": "3PA per game", "stat1_val": "35+",
            "stat2_label": "vs 2010", "stat2_val": "13 avg",
            "stat3_label": "EV per shot", "stat3_val": "1.05 pts",
            "img_color": "#f97316"
        },
        {
            "id": "sport_3",
            "title": "Marathon Training: 80/20 Method",
            "subtitle": "Polarized training intensity distribution",
            "body": "Elite marathoners do 80% of training at easy pace (Zone 1–2) and 20% at high intensity. Most amateurs do 50–60% at medium intensity — the worst zone for adaptation. Easy runs build aerobic base; hard efforts build speed.",
            "tag": "Running",
            "stat1_label": "Easy Training", "stat1_val": "80%",
            "stat2_label": "Hard Training", "stat2_val": "20%",
            "stat3_label": "World Record", "stat3_val": "2:00:35",
            "img_color": "#059669"
        },
        {
            "id": "sport_4",
            "title": "Chess: The Engine Era",
            "subtitle": "How AI changed the royal game",
            "body": "Stockfish 16 plays at ~3600 ELO — Magnus Carlsen peaks at 2882. Modern chess prep is engine-driven: novelties are prepared to move 30+. Alpha Zero's self-play revealed non-intuitive positional sacrifices humans now study.",
            "tag": "Chess",
            "stat1_label": "Engine ELO", "stat1_val": "3,600",
            "stat2_label": "Magnus Peak", "stat2_val": "2,882",
            "stat3_label": "Prep Depth", "stat3_val": "30+ moves",
            "img_color": "#1e293b"
        }
    ]
}

# ══════════════════════════════════════════════════
# DATABASE
# ══════════════════════════════════════════════════

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS category_clicks (
        category TEXT PRIMARY KEY,
        click_count INTEGER DEFAULT 0,
        last_clicked TIMESTAMP
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS card_clicks (
        card_id TEXT PRIMARY KEY,
        category TEXT,
        click_count INTEGER DEFAULT 0,
        last_clicked TIMESTAMP
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS user_prefs (
        key TEXT PRIMARY KEY,
        value TEXT
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS saved_cards (
        card_id TEXT PRIMARY KEY,
        saved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')

    # Seed categories
    for cat in CATEGORIES:
        c.execute("INSERT OR IGNORE INTO category_clicks (category, click_count) VALUES (?, 0)", (cat,))

    # Seed all cards
    for cat, cards in CARDS.items():
        for card in cards:
            c.execute("INSERT OR IGNORE INTO card_clicks (card_id, category, click_count) VALUES (?, ?, 0)",
                      (card['id'], cat))

    # Dwell time tracking per card
    c.execute('''CREATE TABLE IF NOT EXISTS card_dwell (
        card_id      TEXT PRIMARY KEY,
        total_dwell  INTEGER DEFAULT 0,
        sessions     INTEGER DEFAULT 0,
        avg_dwell    REAL DEFAULT 0.0
    )''')

    # Seed dwell rows for all cards
    for cat, cards in CARDS.items():
        for card in cards:
            c.execute("INSERT OR IGNORE INTO card_dwell (card_id) VALUES (?)", (card['id'],))

    # Seed prefs
    c.execute("INSERT OR IGNORE INTO user_prefs (key, value) VALUES ('dark_mode', 'auto')")
    c.execute("INSERT OR IGNORE INTO user_prefs (key, value) VALUES ('font_size', 'medium')")
    c.execute("INSERT OR IGNORE INTO user_prefs (key, value) VALUES ('active_category', 'all')")
    c.execute("INSERT OR IGNORE INTO user_prefs (key, value) VALUES ('cold_start_done', 'false')")

    conn.commit()
    conn.close()

# ── HELPERS ──

def get_pref(key):
    conn = get_db()
    row = conn.execute("SELECT value FROM user_prefs WHERE key=?", (key,)).fetchone()
    conn.close()
    return row['value'] if row else None

def set_pref(key, value):
    conn = get_db()
    conn.execute("INSERT OR REPLACE INTO user_prefs (key, value) VALUES (?,?)", (key, value))
    conn.commit()
    conn.close()

# def should_dark():
#     p = get_pref('dark_mode')
#     if p == 'on': return True
#     if p == 'off': return False
#     return datetime.now().hour >= 19

#night mode as per time
def should_dark():
    # dark mode after 7 PM, light otherwise
    hour = datetime.now().hour
    return hour >= 19 or hour < 18  # dark from 7 PM to 6:59 AM

def get_font(): return get_pref('font_size') or 'medium'

def get_category_order():
    conn = get_db()
    rows = conn.execute('''
        SELECT category, click_count, last_clicked FROM category_clicks
    ''').fetchall()
    conn.close()
    conn2 = get_db()
    now = datetime.utcnow()
    cutoff = now - timedelta(seconds=120)
    scored = []
    # Get avg dwell per category
    dwell_rows = conn2.execute('''
        SELECT cc.category, AVG(cd.avg_dwell) as cat_avg_dwell
        FROM card_clicks cc
        LEFT JOIN card_dwell cd ON cc.card_id = cd.card_id
        WHERE cd.sessions > 0
        GROUP BY cc.category
    ''').fetchall()
    conn2.close()
    cat_dwell = {r['category']: r['cat_avg_dwell'] or 0 for r in dwell_rows}

    for r in rows:
        score = r['click_count']
        # Recency bonus
        if r['last_clicked']:
            lv = datetime.strptime(r['last_clicked'][:19], '%Y-%m-%d %H:%M:%S')
            if lv >= cutoff:
                score += 3
        # Dwell weight for this category
        avg_dwell = cat_dwell.get(r['category'], 0)
        score += get_dwell_weight(avg_dwell)
        scored.append({
            'category': r['category'],
            'score': score,
            'clicks': r['click_count'],
            'avg_dwell': round(avg_dwell, 1),
            **CATEGORIES[r['category']]
        })
    scored.sort(key=lambda x: (-x['score'], x['category']))
    return scored

def get_card_clicks():
    conn = get_db()
    rows = conn.execute("SELECT card_id, click_count FROM card_clicks").fetchall()
    conn.close()
    return {r['card_id']: r['click_count'] for r in rows}

def get_saved_cards():
    conn = get_db()
    rows = conn.execute("SELECT card_id FROM saved_cards").fetchall()
    conn.close()
    return {r['card_id'] for r in rows}

def get_dwell_data():
    """Returns dict of card_id -> {total, sessions, avg} dwell info"""
    conn = get_db()
    rows = conn.execute("SELECT card_id, total_dwell, sessions, avg_dwell FROM card_dwell").fetchall()
    conn.close()
    return {r['card_id']: {
        'total': r['total_dwell'],
        'sessions': r['sessions'],
        'avg': round(r['avg_dwell'], 1)
    } for r in rows}

def get_dwell_weight(avg_seconds):
    """Convert avg dwell seconds into a score bonus"""
    if avg_seconds < 30:   return 0
    if avg_seconds < 90:  return 1   # 30s–2min
    if avg_seconds < 100:  return 2   # 2–4min
    return 3                           # 4min+

def fmt_dwell(seconds):
    """Format seconds into human readable string"""
    if seconds < 60:
        return f"{int(seconds)}s"
    mins = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{mins}m {secs:02d}s" if secs else f"{mins}m"

def get_interest_badge(clicks, avg_dwell, is_saved):
    dw = get_dwell_weight(avg_dwell)

    if clicks >= 3:
        # If there’s enough dwell, also show 'top'
        if dw >= 1:
            return ('top', '🔥 ⭐ Top Pick')
        return ('hot', '🔥 Hot')

    if dw >= 3:
        return ('deep', f'⭐ Deep Read · {fmt_dwell(avg_dwell)}')
    if dw >= 2:
        return ('interested', f'⏱ Interested · {fmt_dwell(avg_dwell)}')
    if dw >= 0:
        return ('skimmed', f'✓ Skimmed · {fmt_dwell(avg_dwell)}')
    if clicks >= 1:
        return ('read', f'✓ Read {clicks}×')

    return (None, None)

# ══════════════════════════════════════════════════
# ROUTES
# ══════════════════════════════════════════════════

@app.route('/')
def index():
    cat_order = get_category_order()
    card_clicks = get_card_clicks()
    saved = get_saved_cards()
    dwell_data = get_dwell_data()
    active_cat = get_pref('active_category') or 'all'
    total_cards = sum(len(v) for v in CARDS.values())
    cold_start_done = get_pref('cold_start_done') == 'true'
    total_cat_clicks = sum(card_clicks.values())
    show_cold_start = not cold_start_done and total_cat_clicks == 0
    return render_template('index.html',
        categories=CATEGORIES,
        category_order=cat_order,
        cards=CARDS,
        card_clicks=card_clicks,
        saved=saved,
        dwell_data=dwell_data,
        dark=should_dark(),
        font_size=get_font(),
        active_cat=active_cat,
        total_cards=total_cards,
        show_cold_start=show_cold_start,
        fmt_dwell=fmt_dwell,
        get_interest_badge=get_interest_badge
    )

@app.route('/card/<card_id>')
def card_detail(card_id):
    # Find card
    card = None
    cat_key = None
    for cat, cards in CARDS.items():
        for c in cards:
            if c['id'] == card_id:
                card = c
                cat_key = cat
                break
    if not card:
        return redirect('/')

    cat_order = get_category_order()
    card_clicks = get_card_clicks()
    saved = get_saved_cards()

    # Related cards (same category, exclude current)
    related = [c for c in CARDS[cat_key] if c['id'] != card_id][:3]

    dwell_data = get_dwell_data()
    card_dwell = dwell_data.get(card_id, {'total': 0, 'sessions': 0, 'avg': 0})
    badge_type, badge_label = get_interest_badge(
        card_clicks.get(card_id, 0),
        card_dwell['avg'],
        card_id in saved
    )
    return render_template('card_detail.html',
        card=card,
        cat_key=cat_key,
        cat=CATEGORIES[cat_key],
        related=related,
        category_order=cat_order,
        card_clicks=card_clicks,
        saved=saved,
        dwell_data=dwell_data,
        card_dwell=card_dwell,
        badge_type=badge_type,
        badge_label=badge_label,
        dark=should_dark(),
        font_size=get_font(),
        fmt_dwell=fmt_dwell,
        get_interest_badge=get_interest_badge
    )

# ══════════════════════════════════════════════════
# API
# ══════════════════════════════════════════════════

@app.route('/api/click_category', methods=['POST'])
def api_click_category():
    data = request.get_json()
    cat = data.get('category')
    if cat and cat in CATEGORIES:
        conn = get_db()
        now = datetime.utcnow()
        conn.execute('''INSERT INTO category_clicks (category, click_count, last_clicked) VALUES (?,1,?)
            ON CONFLICT(category) DO UPDATE SET click_count=click_count+1, last_clicked=?''',
            (cat, now, now))
        conn.commit()
        conn.close()
        set_pref('active_category', cat)
    return jsonify({'status': 'ok', 'category_order': get_category_order()})

@app.route('/api/click_card', methods=['POST'])
def api_click_card():
    data = request.get_json()
    card_id = data.get('card_id')
    if card_id:
        conn = get_db()
        now = datetime.utcnow()
        conn.execute('''INSERT INTO card_clicks (card_id, click_count, last_clicked) VALUES (?,1,?)
            ON CONFLICT(card_id) DO UPDATE SET click_count=click_count+1, last_clicked=?''',
            (card_id, now, now))
        conn.commit()
        conn.close()
    return jsonify({'status': 'ok'})

@app.route('/api/save_card', methods=['POST'])
def api_save_card():
    data = request.get_json()
    card_id = data.get('card_id')
    action = data.get('action', 'toggle')
    conn = get_db()
    saved = {r['card_id'] for r in conn.execute("SELECT card_id FROM saved_cards").fetchall()}
    if card_id in saved:
        conn.execute("DELETE FROM saved_cards WHERE card_id=?", (card_id,))
        is_saved = False
    else:
        conn.execute("INSERT OR IGNORE INTO saved_cards (card_id) VALUES (?)", (card_id,))
        is_saved = True
    conn.commit()
    conn.close()
    return jsonify({'status': 'ok', 'saved': is_saved})

# @app.route('/api/dark_mode', methods=['POST'])
# def api_dark_mode():
#     data = request.get_json()
#     set_pref('dark_mode', data.get('mode', 'auto'))
#     return jsonify({'status': 'ok', 'active': should_dark()})
@app.route('/api/dark_mode', methods=['GET', 'POST'])
def api_dark_mode():
    # ignore any saved preference, just return dark/light based on time
    active = should_dark()
    return jsonify({'status': 'ok', 'active': active})

@app.route('/api/font_size', methods=['POST'])
def api_font_size():
    data = request.get_json()
    set_pref('font_size', data.get('size', 'medium'))
    return jsonify({'status': 'ok'})

@app.route('/api/stats')
def api_stats():
    conn = get_db()
    # Only count as "top" if at least 1 click has happened
    top_cat = conn.execute(
        "SELECT category FROM category_clicks WHERE click_count > 0 ORDER BY click_count DESC LIMIT 1"
    ).fetchone()
    top_card = conn.execute(
        "SELECT card_id FROM card_clicks WHERE click_count > 0 ORDER BY click_count DESC LIMIT 1"
    ).fetchone()
    total_clicks = conn.execute("SELECT SUM(click_count) as t FROM card_clicks").fetchone()['t'] or 0
    cat_total = conn.execute("SELECT SUM(click_count) as t FROM category_clicks").fetchone()['t'] or 0
    saved_count = conn.execute("SELECT COUNT(*) as c FROM saved_cards").fetchone()['c']
    cat_data = conn.execute("SELECT category, click_count FROM category_clicks ORDER BY click_count DESC").fetchall()
    card_data = conn.execute("SELECT card_id, click_count FROM card_clicks WHERE click_count > 0 ORDER BY click_count DESC LIMIT 10").fetchall()
    conn.close()
    return jsonify({
        'top_category': top_cat['category'] if top_cat else None,
        'top_card': top_card['card_id'] if top_card else None,
        'total_card_clicks': total_clicks,
        'total_category_clicks': cat_total,
        'saved_count': saved_count,
        'category_clicks': [{'category': r['category'], 'clicks': r['click_count']} for r in cat_data],
        'top_cards': [{'card_id': r['card_id'], 'clicks': r['click_count']} for r in card_data],
        'dark_mode': should_dark(),
        'font_size': get_font(),
        'category_order': get_category_order()
    })


@app.route('/api/dwell', methods=['POST'])
def api_dwell():
    """Record dwell time for a card and update category score"""
    data = request.get_json()
    card_id = data.get('card_id')
    seconds = int(data.get('seconds', 0))
    if card_id and seconds >= 5:  # ignore sub-5s accidental opens
        conn = get_db()
        conn.execute('''
            INSERT INTO card_dwell (card_id, total_dwell, sessions, avg_dwell)
            VALUES (?, ?, 1, ?)
            ON CONFLICT(card_id) DO UPDATE SET
                total_dwell = total_dwell + ?,
                sessions    = sessions + 1,
                avg_dwell   = CAST(total_dwell + ? AS REAL) / (sessions + 1)
        ''', (card_id, seconds, seconds, seconds, seconds))
        conn.commit()
        conn.close()
    return jsonify({'status': 'ok', 'seconds_recorded': seconds})


@app.route('/api/cold_start', methods=['POST'])
def api_cold_start():
    """Seed category scores from cold start interest selection"""
    data = request.get_json()
    selected = data.get('categories', [])
    conn = get_db()
    now = datetime.utcnow()
    for cat in selected:
        if cat in CATEGORIES:
            conn.execute('''
                INSERT INTO category_clicks (category, click_count, last_clicked)
                VALUES (?, 3, ?)
                ON CONFLICT(category) DO UPDATE SET
                    click_count = click_count + 3,
                    last_clicked = ?
            ''', (cat, now, now))
    conn.commit()
    conn.close()
    set_pref('cold_start_done', 'true')
    set_pref('active_category', 'all')
    return jsonify({'status': 'ok', 'seeded': selected, 'category_order': get_category_order()})


@app.route('/api/reset', methods=['POST'])
def api_reset():
    """Hard reset all tracking data — useful for demo/testing"""
    conn = get_db()
    conn.execute("UPDATE category_clicks SET click_count=0, last_clicked=NULL")
    conn.execute("UPDATE card_clicks SET click_count=0, last_clicked=NULL")
    conn.execute("UPDATE card_dwell SET total_dwell=0, sessions=0, avg_dwell=0.0")
    conn.execute("DELETE FROM saved_cards")
    conn.execute("UPDATE user_prefs SET value='all' WHERE key='active_category'")
    conn.execute("UPDATE user_prefs SET value='false' WHERE key='cold_start_done'")
    conn.commit()
    conn.close()
    return jsonify({'status': 'ok', 'message': 'All tracking data reset to zero'})

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
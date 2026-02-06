# DrugBank Integration Guide

## Step 1: Get DrugBank License (FREE for Academic Use)

1. Visit: https://go.drugbank.com/releases/latest
2. Click "Request Academic License"
3. Fill form with:
   - University email (.edu or .ac.in)
   - Project: "PrismCare - Drug Interaction Analysis"
   - Purpose: "Academic Research"
4. Wait 24-48 hours for approval email

## Step 2: Download DrugBank Database

1. After approval, log in to DrugBank
2. Go to Downloads section
3. Download: **"All Drugs" → Full Database (XML)**
4. File size: ~1.5GB
5. Save as: `drugbank_all_full_database.xml`

## Step 3: Parse DrugBank XML

```bash
# Place the downloaded XML file in backend directory
cd a:\Final_Year_Project\Project\backend

# Run the parser
python parse_drugbank.py
```

**Output**: `data/interactions.json` with 10,000 interactions

## Step 4: Test Updated AI Engine

```bash
# Test the new ai_engine with DrugBank data
python ai_engine.py
```

You should see:
```
📊 Database Statistics:
   Total interactions: 10000
   Source: DrugBank Database
   Severity breakdown: {'High': 4500, 'Moderate': 4500, 'Low': 1000}
```

## Step 5: Restart Your Servers

```bash
# Terminal 1: Mock ABDM Server
python mock_abdm_server.py

# Terminal 2: Main API (will auto-load new interactions)
python app.py
```

## Configuration

Edit `parse_drugbank.py` line 186 to change number of interactions:

```python
MAX_INTERACTIONS = 10000  # Default: 10,000 interactions
# Increase to 50000 for more, or set to None for ALL interactions
```

## Troubleshooting

**Error: File not found**
- Make sure XML file is named exactly: `drugbank_all_full_database.xml`
- Place it in `backend/` directory

**Error: Memory issues**
- Start with MAX_INTERACTIONS = 500
- Gradually increase

**Slow parsing**
- Normal! 10,000 interactions takes ~15-20 minutes
- 50,000 interactions takes ~60-90 minutes
- For testing, reduce MAX_INTERACTIONS to 1000 (~2-3 minutes)

## Next Steps

After DrugBank integration:
1. ✅ Step 2: Add BioBERT (better matching)
2. ✅ Step 3: Drug normalization (brand names)
3. ✅ Step 4: LLM fallback (unknown interactions)

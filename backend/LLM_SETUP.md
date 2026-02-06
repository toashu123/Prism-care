# LLM Integration Setup Guide

## Overview

PrismCare now supports Google Gemini LLM for enhanced drug interaction analysis:
- **Patient-friendly explanations** - Simplifies medical jargon
- **Doctor-technical explanations** - Adds clinical depth and recommendations
- **Fallback detection** - Analyzes unknown drug interactions not in database

---

## Step 1: Get Google Gemini API Key (FREE)

1. Visit: **https://aistudio.google.com/app/apikey**
2. Sign in with your Google account
3. Click **"Create API Key"**
4. Copy the API key (starts with `AIza...`)

> [!NOTE]
> The free tier includes 60 requests per minute, which is more than enough for development and testing.

---

## Step 2: Install Dependencies

```bash
cd A:\Final_Year_Project\Project\backend

# Install new dependencies
pip install google-generativeai python-dotenv
```

Or install all dependencies:
```bash
pip install -r requirements.txt
```

---

## Step 3: Configure Environment Variables

1. **Create `.env` file** in the `backend/` directory:

```bash
# Copy the example file
copy .env.example .env
```

2. **Edit `.env` file** and add your API key:

```env
# Google Gemini API Key
GEMINI_API_KEY=AIza...your_actual_key_here

# Enable LLM features
USE_LLM=true

# Model to use (gemini-1.5-flash is faster and cheaper)
LLM_MODEL=gemini-1.5-flash
```

> [!IMPORTANT]
> Never commit the `.env` file to Git! It's already in `.gitignore`.

---

## Step 4: Test LLM Service

Test the LLM service standalone:

```bash
cd A:\Final_Year_Project\Project\backend
python llm_service.py
```

**Expected Output**:
```
============================================================
🧠 LLM Service Test
============================================================

📊 Status:
   Gemini Available: True
   API Key Set: Yes
   LLM Enabled: True
   Model: gemini-1.5-flash
   Service Ready: True

============================================================
📋 Test 1: Patient Explanation Enhancement
============================================================

Original (Technical):
Concurrent use of aspirin and warfarin significantly increases bleeding risk...

Enhanced (Patient-Friendly):
Taking aspirin with warfarin can make it much harder for your blood to clot...

[... more test output ...]

✅ LLM Service Test Complete!
```

---

## Step 5: Test AI Engine with LLM

```bash
python ai_engine.py
```

The AI engine will now show LLM enhancement messages when analyzing interactions.

---

## Step 6: Start the API Server

```bash
# Terminal 1: Mock ABDM Server
python mock_abdm_server.py

# Terminal 2: Main API Server
python app.py
```

**Look for this in the output**:
```
🚀 PrismCare API Server Starting...
📍 Running on: http://localhost:5000
🔗 ABDM Server: http://localhost:8080
🤖 LLM Enabled: True
💡 LLM features enabled - ensure GEMINI_API_KEY is set in .env
```

---

## Step 7: Test API Endpoints

### Check LLM Status

```bash
curl http://localhost:5000/api/llm/status
```

**Expected Response**:
```json
{
  "llm_enabled": true,
  "llm_available": true,
  "api_key_set": true,
  "model": "gemini-1.5-flash",
  "status": "ready"
}
```

### Test Drug Validation with LLM

```bash
curl -X POST http://localhost:5000/api/validate \
  -H "Content-Type: application/json" \
  -d '{
    "history": ["Warfarin"],
    "new_medicine": "Aspirin",
    "use_llm": true,
    "patient_age": 65
  }'
```

**Response will include**:
- `llm_used: true` - Indicates LLM was used
- Enhanced patient explanation (simple language)
- Enhanced doctor explanation (clinical depth)

---

## Configuration Options

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `GEMINI_API_KEY` | (required) | Your Google Gemini API key |
| `USE_LLM` | `false` | Enable/disable LLM features globally |
| `LLM_MODEL` | `gemini-1.5-flash` | Model to use (`gemini-1.5-flash` or `gemini-1.5-pro`) |

### API Request Parameters

When calling `/api/validate`, you can include:

```json
{
  "history": ["Drug1", "Drug2"],
  "new_medicine": "Drug3",
  "use_llm": true,           // Override global USE_LLM setting
  "patient_age": 65,          // Optional: for personalized analysis
  "patient_conditions": []    // Optional: list of conditions
}
```

---

## How It Works

### 1. **Known Interaction** (Found in DrugBank)

```
User checks: Aspirin + Warfarin
    ↓
ChromaDB finds interaction
    ↓
LLM enhances explanations:
  - Patient: Simplifies medical jargon
  - Doctor: Adds clinical recommendations
    ↓
Returns enhanced result
```

### 2. **Unknown Interaction** (Not in Database)

```
User checks: Paracetamol + Ibuprofen
    ↓
ChromaDB finds nothing
    ↓
LLM analyzes interaction:
  - Checks pharmacology
  - Predicts potential risks
  - Provides recommendations
    ↓
Returns AI-predicted result (lower confidence)
```

---

## Troubleshooting

### ❌ Error: "LLM service not available"

**Solution**: Install dependencies
```bash
pip install google-generativeai python-dotenv
```

### ❌ Error: "API key not found"

**Solution**: 
1. Check `.env` file exists in `backend/` directory
2. Verify `GEMINI_API_KEY` is set correctly
3. Restart the server after adding the key

### ❌ Error: "API quota exceeded"

**Solution**: 
- Free tier: 60 requests/minute
- Wait a minute or upgrade to paid tier
- Reduce `USE_LLM=false` temporarily

### ⚠️ LLM returns generic responses

**Possible causes**:
- API key invalid
- Network issues
- Model overloaded

**Solution**: Check API status at https://status.cloud.google.com/

---

## Disabling LLM Features

To disable LLM and use only the database:

**Option 1**: Set in `.env`
```env
USE_LLM=false
```

**Option 2**: Per-request override
```json
{
  "use_llm": false
}
```

The system will gracefully fall back to database-only mode.

---

## Model Comparison

| Model | Speed | Cost | Quality | Best For |
|-------|-------|------|---------|----------|
| `gemini-1.5-flash` | ⚡ Fast | 💰 Cheap | ✅ Good | Development, Testing |
| `gemini-1.5-pro` | 🐌 Slower | 💰💰 More | ✅✅ Better | Production, Complex cases |

**Recommendation**: Use `gemini-1.5-flash` for your project (it's free and fast).

---

## Security Best Practices

1. ✅ **Never commit `.env` file** - Already in `.gitignore`
2. ✅ **Use environment variables** - Don't hardcode API keys
3. ✅ **Rotate API keys** - If accidentally exposed
4. ✅ **Monitor usage** - Check Google AI Studio dashboard

---

## Next Steps

After LLM integration is working:

1. **Test with Frontend** - Verify patient/doctor dashboards show enhanced explanations
2. **Add More Features**:
   - Drug name normalization
   - OpenFDA API integration
   - PubMed citations
3. **Optimize Prompts** - Fine-tune for better medical accuracy

---

## Support

- **Google Gemini Docs**: https://ai.google.dev/docs
- **API Key Management**: https://aistudio.google.com/app/apikey
- **PrismCare Issues**: Check backend logs for detailed error messages

---

**Made with ❤️ for healthcare**

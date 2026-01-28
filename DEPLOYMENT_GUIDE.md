# 🚀 HCC Sentinel: Full Deployment Guide

This guide ensures anyone can get the project up and running from a fresh clone. 

---

## 🛠️ Phase 1: Accounts & Global Tools

### 1. Install Node.js & Firebase Tools
Ensure you have Node.js installed, then run:
```powershell
npm install -g firebase-tools
```

### 2. Login & Link Project
```powershell
firebase login
firebase use hcc-sentinel-6ae89
```

---

## ☁️ Phase 2: Google Cloud Configuration (CLI Method)

### 3. Enable Required APIs
Ensure the **Google Cloud SDK (gcloud)** is installed, then run:
```powershell
gcloud services enable genai.googleapis.com `
    cloudfunctions.googleapis.com `
    run.googleapis.com `
    secretmanager.googleapis.com `
    cloudbuild.googleapis.com `
    artifactregistry.googleapis.com
```

### 4. Set Gemini API Key
1. Get a key from **[Google AI Studio](https://aistudio.google.com/app/apikey)**.
2. Store it securely in Firebase:
   ```powershell
   firebase functions:secrets:set GOOGLE_API_KEY
   ```

---

## 🏗️ Phase 3: Firebase Services Setup

### 5. Authentication (User Creation)
1. Go to the **Firebase Console** -> **Authentication**.
2. Click **Add User**.

### 6. Database & Storage
1. **Firestore**: Click "Create Database" -> Start in **Production Mode** -> Choose a location (e.g., `us-central1`).
2. **Storage**: Click "Get Started" -> Start in **Production Mode**.

---

## 🚀 Phase 4: The "First Time" Deploy

### 7. Deploy Rules & Functions
```powershell
firebase deploy --only firestore,storage
firebase deploy --only functions
```

### 8. Build & Deploy the Dashboard
```powershell
# Build the React App
cd frontend
npm install
npm run build
cd ..

# Push to Hosting
firebase deploy --only hosting
```

---

## 🔄 Phase 5: Fast Re-deploy (Maintenance)

If you have made code changes and just want to push updates, use these shorthand commands:

### Update Backend Only
```powershell
firebase deploy --only functions
```

### Update UI Only
```powershell
cd frontend
npm run build
cd ..
firebase deploy --only hosting
```

### Update Everything
```powershell
npm run build --prefix frontend && firebase deploy
```

---

## 🕵️ Verification
1. Open your **Hosting URL** (printed after deployment).
2. Login with the credentials from Phase 3.
3. Upload a file and watch the "Real-Time Tracking" updates!

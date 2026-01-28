# 📋 HCC Sentinel: Project Summary

## **Objective**
To build a robust, scalable pipeline that automates the extraction and validation of HCC-relevant medical conditions from clinical progress notes, solving for the complexity of inconsistent medical terminology and strict documentation requirements.

---

## **Technical Implementation**

### **1. Intelligent Orchestration (LangGraph)**
Instead of a simple linear script, the system uses a **State Graph** to handle the medical coding lifecycle. This allows for:
- **Resilient Segmentation**: Separating the raw clinical note into manageable assessment blocks.
- **Contextual Extraction**: Using Gemini to parse complex, abbreviated medical text into structured JSON models.
- **Post-Extraction Validation**: A dedicated node that cross-references AI output with the local `HCC_relevant_codes.csv` using strict regex matching.

### **2. Cloud Infrastructure (Firebase + GCP)**
The transition to a serverless architecture ensures the system can scale from one note to thousands:
- **Event-Driven**: Uploading a file to Storage triggers a Firestore job, which in turn triggers the Cloud Function.
- **Secrets Management**: Sensitive Gemini API keys are handled via Google Secret Manager, never exposed in the code or environment variables.
- **Cold-Start Optimization**: "Deep Lazy Loading" was implemented in the Cloud Functions to ensure 100% successful deployments within Google's scan timeouts.

### **3. Performance & Quota Optimization**
To handle the "Free Tier" limitations of the Gemini API:
- **Managed Parallelism**: Deployments are capped at 2 simultaneous instances, creating a virtual "processing queue" that prevents billing surprises and rate-limit blocks.
- **Model Tiers**: The system is dynamically configured to use high-throughput "Lite" models (e.g., `gemini-2.0-flash-lite`) which offer up to 1,000 requests per day.

---

## **Business Outcomes**
- **Consistency**: 100% of extracted codes are automatically validated against the HCC reference list.
- **Scalability**: High-throughput processing allows for bulk medical note audits without manual overhead.
- **Verification**: A dedicated Dashboard allows clinicians to review extracted results side-by-side with original documentation, ensuring complete transparency in the coding process.

---

## **Design Decisions**
- **Chosen UI**: React/Vite was selected over Streamlit for the production interface to provide faster state updates through Firestore listeners and a more premium user experience.
- **Async Bridge**: Implemented a "Managed Loop Bridge" in the Cloud Function to safely execute asynchronous AI pipelines within the standard synchronous Firebase event handler, resolving a critical gRPC event loop conflict.

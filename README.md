# 🕵️ Chronos - AI-Powered Crime Analysis System

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/streamlit-1.28+-FF4B4B.svg)](https://streamlit.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> **Chronos** is an advanced RAG (Retrieval-Augmented Generation) system designed for criminal investigation analysis. It uses AI to analyze case files, identify patterns, connect evidence, and provide actionable investigative recommendations.

---

## 📖 Description

**Chronos** combines cutting-edge artificial intelligence with forensic science principles to revolutionize criminal investigation analysis. Built on a Retrieval-Augmented Generation (RAG) architecture, Chronos processes multiple case files simultaneously, extracting entities, identifying patterns, and providing professional-grade investigative insights.

### What Makes Chronos Unique?

🔍 **Intelligent Multi-Case Analysis**
- Processes unlimited case documents (PDF, TXT, DOCX)
- Automatically extracts suspects, victims, evidence, locations, and relationships
- Identifies patterns across seemingly unrelated cases
- Builds comprehensive entity relationship networks

🧠 **Professional Forensic Framework**
- Behavioral profiling based on investigative psychology
- Victimology analysis for pattern recognition
- Modus Operandi (MO) detection and comparison
- Crime scene analysis and evidence correlation
- Timeline reconstruction across multiple incidents

💡 **Actionable Intelligence**
- Natural language queries - ask questions like talking to a detective
- Automated recommendations for next investigative steps
- Evidence gap identification
- Suspect connection mapping
- Geographic and temporal pattern analysis

🎨 **Modern Detective Interface**
- Professional dark-themed UI designed for investigators
- Real-time chat interface with AI analyst
- Interactive network graphs showing case connections
- Multi-page dashboard for comprehensive analysis
- Export-ready reports and findings

### Technology Stack

- **AI Engine:** Anthropic Claude (Sonnet 4) for advanced reasoning
- **Embeddings:** Sentence Transformers for semantic understanding
- **Vector Database:** FAISS for lightning-fast similarity search
- **Entity Extraction:** SpaCy NLP for automatic information extraction
- **Visualization:** NetworkX and Matplotlib for relationship graphs
- **Frontend:** Streamlit for responsive web interface

### Use Cases

✅ **Law Enforcement:** Analyze multiple case files for serial crime patterns  
✅ **Cold Case Units:** Find missed connections in historical cases  
✅ **Criminal Intelligence:** Identify suspect networks and associations  
✅ **Forensic Research:** Study crime patterns and behavioral signatures  
✅ **Training & Education:** Demonstrate investigative techniques  

---

## 🚀 Installation

### Prerequisites
- **Python 3.8 or higher** - [Download Python](https://www.python.org/downloads/)
- **pip** - Python package manager (included with Python)
- **Git** - Optional, for cloning repository

### Step-by-Step Setup

#### Step 1: Clone or Download the Repository
```bash
# Option A: Clone with Git
git clone https://github.com/yourusername/chronos.git
cd chronos

# Option B: Download ZIP
# Download from GitHub and extract to your desired location
# Then navigate to the folder in Command Prompt
```

#### Step 2: Create Virtual Environment
Creating a virtual environment keeps your project dependencies isolated.

**Windows:**
```bash
python -m venv .venv
.venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

You should see `(.venv)` appear in your command prompt.

#### Step 3: Install Required Dependencies
```bash
pip install -r requirements.txt
```

**Required packages (automatically installed):**
```txt
streamlit==1.28.0              # Web interface framework
sentence-transformers==2.2.2   # Text embedding models
faiss-cpu==1.7.4              # Vector similarity search
anthropic==0.7.0              # Claude AI API
networkx==3.1                 # Graph analysis
matplotlib==3.7.2             # Visualizations
PyPDF2==3.0.1                # PDF processing
python-docx==1.1.0           # Word document processing
numpy==1.24.3                # Numerical computations
spacy==3.7.2                 # Natural language processing
```

#### Step 4: Download SpaCy Language Model
SpaCy requires a language model for entity extraction:
```bash
python -m spacy download en_core_web_sm
```

#### Step 5: Set Up Anthropic API Key
You need an API key to use Claude AI.

1. **Get your API key:** Visit [https://console.anthropic.com/](https://console.anthropic.com/)
2. **Create account** and generate an API key
3. **Create `.env` file** in the root directory:

**Windows:**
```bash
echo ANTHROPIC_API_KEY=your_api_key_here > .env
```

**macOS/Linux:**
```bash
echo "ANTHROPIC_API_KEY=your_api_key_here" > .env
```

Or manually create a file named `.env` with:
```
ANTHROPIC_API_KEY=sk-ant-api03-your-actual-key-here
```

#### Step 6: Create Required Directories
```bash
# Windows
mkdir data
mkdir indexes
mkdir case_pdfs

# macOS/Linux
mkdir -p data indexes case_pdfs
```

Your folder structure should now look like:
```
chronos/
├── .venv/                 # Virtual environment
├── streamlit_app/         # Application files
├── chronos/              # Core engine
├── data/                 # Generated data (empty initially)
├── indexes/              # Vector indexes (empty initially)
├── case_pdfs/           # Your case files go here
├── .env                 # API key (you created this)
└── requirements.txt     # Dependencies list
```

#### Step 7: Verify Installation
Test that everything is installed correctly:
```bash
python -c "import streamlit; import anthropic; import faiss; print('✅ All dependencies installed!')"
```

You should see: `✅ All dependencies installed!`

---

## 🎮 Quick Start

### Launch the Application
```bash
streamlit run streamlit_app/Chat.py
```

The application will automatically open in your browser at `http://localhost:8501`

If it doesn't open automatically, manually visit: `http://localhost:8501`

### First Time Setup

1. **Upload Case Files** - Go to "Upload" page and add your case documents
2. **Process Documents** - Click "Process Documents" and wait for indexing
3. **Start Investigating** - Return to "Chat" page and ask questions!

---

## 📸 Screenshots & Features

### Main Dashboard - Command Center
![Chronos Dashboard](screenshots/dashboard.png)

The **Command Center** is your central hub for criminal investigation analysis. Features include:
- 🎯 Quick access navigation sidebar
- 💬 AI-powered chat interface
- 📊 Real-time case processing status
- 🕵️ Professional detective-themed dark mode

---

### Document Upload Interface
![Upload Page](screenshots/upload.png)

**Upload and process your case files effortlessly:**
- ✅ Drag-and-drop or browse for files
- ✅ Supports PDF, TXT, and DOCX formats
- ✅ Multi-file upload (process entire case folders at once)
- ✅ Real-time processing progress bars
- ✅ Automatic entity extraction and indexing
- ✅ Vector embedding for semantic search

**How to use:**
1. Click "Browse files" or drag files into the upload area
2. Select multiple files using Ctrl+Click (Windows) or Cmd+Click (Mac)
3. Click "Process Documents" button
4. Wait for the green success message

---

### AI Chat Interface
![Chat Interface](screenshots/chat.png)

**Interact with your AI investigative analyst:**
- 💬 Natural language queries - ask questions in plain English
- ⚡ Instant responses with professional forensic analysis
- 📋 **Quick Summary** - 2-3 line direct answers
- 🎯 **Actionable Recommendations** - Highlighted key next steps
- 📄 **Full Analysis** - Expandable detailed breakdown

**Sample conversation flow:**
```
You: "Who are the suspects in these cases?"
AI: Provides summary, recommendations, and full analysis

You: "What evidence connects them?"
AI: Lists physical evidence, DNA, patterns, timelines

You: "What should we investigate next?"
AI: Prioritized action items with reasoning
```

---

### Full Analysis View
![Full Analysis](screenshots/full_analysis.png)

Click **"VIEW FULL ANALYSIS"** to expand the complete forensic breakdown:

**Includes:**
- 🔍 **Crime Scene Analysis** - Physical evidence, location details
- 👤 **Victimology** - Victim profiles, risk factors, commonalities
- 🧠 **Behavioral Profiling** - Suspect psychology, motivations
- 🎯 **Modus Operandi (MO)** - Methods, signatures, patterns
- ⏱️ **Timeline Reconstruction** - Sequence of events
- 🔗 **Case Connections** - Links between incidents
- 📊 **Evidence Correlation** - Physical, digital, testimonial
- 💡 **Investigative Strategy** - Recommended approaches

---

### Network Graph Visualization
![Graph Visualization](screenshots/graph.png)

**Visual representation of entity relationships:**
- 🔵 **Blue nodes** - Suspects and persons of interest
- 🟢 **Green nodes** - Victims
- 🔴 **Red nodes** - Physical evidence
- 🟠 **Orange nodes** - Locations
- ➡️ **Connecting lines** - Relationships and associations

**Features:**
- Interactive graph - hover to see details
- Zoom and pan for detailed exploration
- Cluster detection - related entities group together
- Connection strength - line thickness shows relationship weight

**Use cases:**
- Identify the "central figure" in criminal networks
- Find unexpected connections between cases
- Map evidence distribution across suspects
- Visualize crime scene relationships

---

## 🧪 Usage Examples

### Example Queries

```
🔍 Pattern Recognition:
"Are these cases connected?"
"What is the killer's signature?"
"Find common evidence across all cases"

🕵️ Suspect Analysis:
"Who is the primary suspect?"
"What is the suspect's behavioral profile?"
"Any known associates?"

📊 Evidence Review:
"List all physical evidence"
"What DNA matches do we have?"
"Timeline of events"

🎯 Investigation Strategy:
"What should we investigate next?"
"Any gaps in the evidence?"
"Recommended follow-up actions"
```

---

## 🧪 Demo: Serial Killer Case Study

The repository includes **5 interconnected sample cases** demonstrating Chronos's analytical power:

### Case Overview
| Case # | Victim | Date | Status | Key Evidence |
|--------|--------|------|--------|--------------|
| 001 | Sarah Mitchell | Jan 15, 2024 | Homicide | DNA, rose, jewelry missing |
| 002 | Jessica Palmer | Mar 22, 2024 | Homicide | DNA match, boot prints |
| 003 | Amanda Rodriguez | May 8, 2024 | Homicide | Same MO, escalation |
| 004 | Rebecca Liu | Jun 24, 2024 | Assault | Survivor, vehicle ID |
| 005 | Olivia Martinez | Jul 30, 2024 | Homicide | Arrest, confession |

### Common Elements Detected by Chronos
✅ **Suspect:** James Fletcher (identified across all cases)  
✅ **MO:** Ligature strangulation, late night, isolated areas  
✅ **Signature:** Red roses left at scene, hair arrangement  
✅ **Physical Evidence:** DNA match, size 11 boot prints, blue fibers  
✅ **Vehicle:** Dark blue Honda Civic, plate XLJ-4B7  
✅ **Geographic:** All within 5-mile radius  
✅ **Victim Profile:** Professional women, 28-32 years old, single  
✅ **Escalation:** Cooling-off periods decreasing (66 days → 47 days)  

### Try These Queries
```
"Who is the suspect across all cases?"
"What is the killer's signature?"
"How are these cases connected?"
"What evidence links James Fletcher to the crimes?"
"What is the escalation pattern?"
"Why did the killer choose these victims?"
"How was he finally caught?"
```

---

## ⚙️ Configuration

### Customizing the System

#### Model Settings
Edit `chronos/config.py` to adjust:

```python
# Embedding Model
EMBEDDING_MODEL = "all-MiniLM-L6-v2"  # Fast and accurate
# Alternative: "all-mpnet-base-v2" for better accuracy

# LLM Model
LLM_MODEL = "claude-sonnet-4-20250514"  # Latest Claude
# Alternative: "claude-opus-4" for maximum intelligence

# Retrieval Settings
TOP_K_RESULTS = 5                # Number of evidence chunks retrieved
SIMILARITY_THRESHOLD = 0.7       # Minimum similarity score

# Vector Database
VECTOR_DIM = 384                 # Embedding dimensions
INDEX_TYPE = "HNSW"             # FAISS index type
```

#### Crime Analysis Framework
Modify `chronos/rag/crime_analyzer.py` to customize:
- Forensic analysis methods
- Behavioral profiling techniques
- Report formatting and structure
- Recommendation generation logic

#### UI Customization
Edit Streamlit pages in `streamlit_app/` to change:
- Color schemes and themes
- Page layouts
- Button behaviors
- Sidebar organization

---

## 🔧 Troubleshooting

### Common Issues and Solutions

#### ❌ Issue: "Import Error: No module named 'chronos'"
**Solution:**
```bash
# Make sure you're in the project directory
cd C:\Users\YourUsername\path\to\chronos

# Set Python path (Windows)
set PYTHONPATH=%cd%

# Set Python path (macOS/Linux)
export PYTHONPATH=$(pwd)

# Run Streamlit
streamlit run streamlit_app/Chat.py
```

#### ❌ Issue: "FAISS index not found"
**Solution:**
```bash
# Delete old corrupted indexes
del indexes\*.* # Windows
rm indexes/*    # macOS/Linux

# Go to Upload page in Streamlit
# Re-upload and process your documents
```

#### ❌ Issue: "Anthropic API Key Error"
**Solution:**
1. Check `.env` file exists in root directory: `dir .env` (Windows) or `ls .env` (macOS/Linux)
2. Verify API key format: Should start with `sk-ant-api03-`
3. Ensure no extra spaces in `.env` file
4. Restart Streamlit after changing `.env`

#### ❌ Issue: "Chat shows no results" or "No evidence found"
**Solution:**
1. Ensure documents are uploaded: Check "Upload" page
2. Verify data files exist:
   ```bash
   dir data\graph.json        # Should show file with size > 0
   dir indexes\*.index        # Should show FAISS index files
   ```
3. If files are missing or 0 bytes, re-process documents
4. Try more specific questions with keywords from your cases

#### ❌ Issue: "Streamlit won't start"
**Solution:**
```bash
# Make sure virtual environment is activated
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # macOS/Linux

# Check Streamlit is installed
pip list | findstr streamlit  # Windows
pip list | grep streamlit     # macOS/Linux

# Reinstall if necessary
pip install --upgrade streamlit
```

#### ❌ Issue: "SpaCy model not found"
**Solution:**
```bash
# Download the model again
python -m spacy download en_core_web_sm

# Verify installation
python -c "import spacy; nlp = spacy.load('en_core_web_sm'); print('✅ Model loaded')"
```

---

## 📁 Project Structure

```
chronos/
│
├── .venv/                      # Virtual environment (created during setup)
│
├── streamlit_app/              # Frontend User Interface
│   ├── Chat.py                # Main chat interface (START HERE)
│   ├── Upload.py              # Document upload & processing
│   └── pages/
│       ├── 1_📊_Graph.py       # Network visualization
│       └── 2_📈_Analytics.py   # Statistical dashboards
│
├── chronos/                    # Core Analysis Engine
│   ├── embeddings/
│   │   └── sentence_transformer_embedder.py  # Text → Vector embeddings
│   │
│   ├── vectorstore/
│   │   └── faiss_hnsw.py      # FAISS vector database
│   │
│   ├── rag/                   # RAG Pipeline
│   │   ├── retriever.py       # Evidence retrieval from vector DB
│   │   ├── generator.py       # AI response generation
│   │   └── crime_analyzer.py  # Forensic analysis engine
│   │
│   ├── extractors/
│   │   └── entity_extractor.py  # NER: suspects, victims, evidence
│   │
│   └── config.py              # System configuration
│
├── data/                       # Runtime Generated Data
│   └── graph.json             # Entity relationship graph (auto-created)
│
├── indexes/                    # Vector Database Files
│   ├── faiss_hnsw.index       # FAISS index (auto-created)
│   └── faiss_hnsw.pkl         # Metadata (auto-created)
│
├── case_pdfs/                  # Your Input Documents
│   └── [place your case files here]
│
├── screenshots/                # README images
│   ├── dashboard.png
│   ├── chat.png
│   ├── upload.png
│   ├── graph.png
│   └── full_analysis.png
│
├── requirements.txt            # Python dependencies
├── .env                        # API keys (create this, not in repo)
├── .gitignore                 # Git ignore rules
├── LICENSE                    # MIT License
└── README.md                  # This file
```

---

## 🤝 Contributing

Contributions are welcome! Here's how you can help improve Chronos:

### How to Contribute

1. **Fork the repository**
   ```bash
   # Click "Fork" button on GitHub
   ```

2. **Clone your fork**
   ```bash
   git clone https://github.com/yourusername/chronos.git
   cd chronos
   ```

3. **Create a feature branch**
   ```bash
   git checkout -b feature/amazing-feature
   ```

4. **Make your changes**
   - Add new features
   - Fix bugs
   - Improve documentation
   - Enhance UI/UX

5. **Commit your changes**
   ```bash
   git add .
   git commit -m "Add amazing feature: description"
   ```

6. **Push to your fork**
   ```bash
   git push origin feature/amazing-feature
   ```

7. **Open a Pull Request**
   - Go to the original repository on GitHub
   - Click "New Pull Request"
   - Describe your changes

### Areas for Contribution
- 🐛 Bug fixes and error handling
- 🎨 UI/UX improvements
- 📚 Documentation and tutorials
- 🧪 Test cases and validation
- 🌐 Multi-language support
- 🔧 Performance optimizations
- 📊 New visualization types

---

## 📜 License

This project is licensed under the **MIT License**.

See the [LICENSE](LICENSE) file for the full license text, or view it below:

```
MIT License

Copyright (c) 2024 [Your Name]

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 🙏 Acknowledgments

This project was built using incredible open-source technologies:

- **[Sentence Transformers](https://www.sbert.net/)** - State-of-the-art text embedding models
- **[FAISS](https://github.com/facebookresearch/faiss)** - Efficient similarity search and clustering
- **[Streamlit](https://streamlit.io/)** - Fast, beautiful web app framework for Python
- **[SpaCy](https://spacy.io/)** - Industrial-strength natural language processing
- **[NetworkX](https://networkx.org/)** - Network analysis and graph visualization
- **[Matplotlib](https://matplotlib.org/)** - Comprehensive data visualization library

Special thanks to the forensic science and investigative psychology communities for their research and methodologies that informed this project.


## 🔮 Future Enhancements

### Planned Features
- [ ] **Multi-language support** - Analyze cases in Spanish, French, Chinese
- [ ] **Image evidence analysis** - OCR and computer vision for photos
- [ ] **Audio/video processing** - Transcript generation and analysis
- [ ] **Real-time collaboration** - Multi-user investigation workspace
- [ ] **Mobile app interface** - iOS/Android access
- [ ] **Advanced timeline builder** - Interactive temporal visualization
- [ ] **Predictive analytics** - Crime pattern forecasting
- [ ] **Database integration** - Connect to law enforcement systems
- [ ] **Report generation** - Export professional PDF reports
- [ ] **Geospatial mapping** - Crime location visualization

### Research Directions
- Machine learning for MO classification
- Automated suspect profiling
- Cold case pattern matching
- Geographic profiling algorithms
- Behavioral signature detection

---

## ⚖️ Legal Disclaimer

This software is designed for **educational, research, and training purposes**. It is not a substitute for professional forensic analysis or legal investigation. Always consult qualified law enforcement and legal professionals for actual criminal cases.

**Important Notes:**
- ⚠️ Not intended for use in active criminal investigations without proper validation
- ⚠️ AI-generated insights should be verified by forensic experts
- ⚠️ Follow all applicable laws and regulations regarding data privacy
- ⚠️ Ensure proper authorization before processing sensitive case files
- ⚠️ Maintain chain of custody for evidence in real investigations

---

<div align="center">

**Built with ❤️ for justice, truth, and the pursuit of knowledge**

[⬆ Back to Top](#-chronos---ai-powered-crime-analysis-system)

</div>
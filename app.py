import streamlit as st
import os
import time
from crypto_utils import encrypt, decrypt
from file_utils import split_file, merge_chunks

# --------- CONFIG ---------
st.set_page_config(
    page_title="HDFS Secure Cloud",
    page_icon="☁️",
    layout="wide",
)

# --------- CSS INJECTION ---------
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600&family=JetBrains+Mono:wght@400;500&display=swap');

    /* Global Styles */
    html, body, [class*="st-"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background: radial-gradient(circle at top right, #1a1f2c, #0b0e14);
    }

    /* Glassmorphism Card */
    .glass-card {
        background: rgba(255, 255, 255, 0.03);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 20px;
        padding: 30px;
        margin-bottom: 20px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
    }

    /* Terminal Console */
    .console-box {
        background: #0d1117;
        border: 1px solid #30363d;
        border-radius: 8px;
        overflow: hidden;
        margin: 20px 0;
        box-shadow: 0 4px 15px rgba(0,0,0,0.5);
    }

    .console-header {
        background: #161b22;
        padding: 8px 15px;
        border-bottom: 1px solid #30363d;
        display: flex;
        align-items: center;
        gap: 8px;
    }

    .dot {
        width: 12px;
        height: 12px;
        border-radius: 50%;
    }
    .red { background: #ff5f56; }
    .yellow { background: #ffbd2e; }
    .green { background: #27c93f; }

    .title {
        color: #8b949e;
        font-size: 0.8rem;
        font-family: 'Inter', sans-serif;
        margin-left: 10px;
    }

    .console-content {
        padding: 15px;
        font-family: 'JetBrains Mono', monospace;
        color: #adbac7;
        font-size: 0.9rem;
        line-height: 1.6;
        min-height: 150px;
        max-height: 400px;
        overflow-y: auto;
    }

    .console-line {
        margin-bottom: 5px;
        animation: fadeIn 0.3s ease-out forwards;
    }

    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(5px); }
        to { opacity: 1; transform: translateY(0); }
    }

    /* Custom Scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
    }
    ::-webkit-scrollbar-track {
        background: transparent;
    }
    ::-webkit-scrollbar-thumb {
        background: #30363d;
        border-radius: 10px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: #484f58;
    }

    /* Buttons */
    .stButton>button {
        border-radius: 10px;
        background: linear-gradient(135deg, #00f2ff 0%, #0072ff 100%);
        color: white;
        border: none;
        padding: 0.6rem 2rem;
        font-weight: 600;
        transition: all 0.3s ease;
        width: 100%;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(0, 242, 255, 0.4);
    }

    /* Inputs */
    .stTextInput>div>div>input {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 10px;
        color: white;
    }
    </style>
    """, unsafe_allow_html=True)

# --------- HELPERS ---------
class StatusConsole:
    def __init__(self, key="main"):
        self.placeholder = st.empty()
        if f"console_lines_{key}" not in st.session_state:
            st.session_state[f"console_lines_{key}"] = []
        self.key = key

    def add_line(self, text, icon="⚡"):
        st.session_state[f"console_lines_{self.key}"].append((icon, text, time.strftime("%H:%M:%S")))
        self.render()

    def clear(self):
        st.session_state[f"console_lines_{self.key}"] = []
        self.render()

    def render(self):
        lines_html = "".join([
            f'<div class="console-line"><span style="color: #6e7681;">[{t}]</span> {i} {l}</div>'
            for i, l, t in st.session_state[f"console_lines_{self.key}"]
        ])
        
        self.placeholder.markdown(f"""
        <div class="console-box">
            <div class="console-header">
                <span class="dot red"></span>
                <span class="dot yellow"></span>
                <span class="dot green"></span>
                <span class="title">Cloud Controller Console - {self.key.upper()}</span>
            </div>
            <div class="console-content">
                {lines_html if lines_html else '<div style="color: #484f58;">Waiting for process...</div>'}
            </div>
        </div>
        """, unsafe_allow_html=True)

# --------- FOLDERS ---------
BASE = "storage"
ORIGINAL = os.path.join(BASE, "original")
ENCRYPTED = os.path.join(BASE, "encrypted")
LOGS = os.path.join(BASE, "logs")
RECON = os.path.join(BASE, "reconstructed")

for folder in [ORIGINAL, ENCRYPTED, LOGS, RECON]:
    os.makedirs(folder, exist_ok=True)

# --------- APP LAYOUT ---------
st.markdown("<h1 style='text-align: center; color: #00f2ff; margin-bottom: 0;'>☁️ HDFS SECURE CLOUD</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #8b949e; margin-bottom: 30px;'>Next-Gen Distributed File System Simulation</p>", unsafe_allow_html=True)

col1, col2 = st.columns([1, 1.2], gap="large")

with col1:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.subheader("📤 File Ingestion")
    uploaded_file = st.file_uploader("Drop your secure payload here", label_visibility="collapsed")
    st.markdown('</div>', unsafe_allow_html=True)

    if uploaded_file:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader("📥 Data Retrieval")
        new_name = st.text_input("Assign retrieval identifier (Optional)")
        retrieve_clicked = st.button("Retrieve from HDFS")
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.info("Upload a file to enable retrieval controls.")

with col2:
    console = StatusConsole(key="upload" if uploaded_file else "idle")
    
    if uploaded_file:
        file_name = uploaded_file.name
        data = uploaded_file.read()

        # Check if already processed to avoid re-running on every click
        if st.session_state.get('last_uploaded') != file_name:
            console.clear()
            console.add_line(f"New file detected: {file_name}", "📁")
            time.sleep(0.5)
            
            console.add_line("Routing to Cloud Controller...", "📡")
            original_path = os.path.join(ORIGINAL, file_name)
            with open(original_path, "wb") as f:
                f.write(data)
            time.sleep(0.8)
            console.add_line("Success: Payload staged in Local Node.", "✅")

            console.add_line("Initiating AES-256-EAX Encryption...", "🔐")
            encrypted_data = encrypt(data)
            enc_path = os.path.join(ENCRYPTED, file_name + ".enc")
            with open(enc_path, "wb") as f:
                f.write(encrypted_data)
            time.sleep(1)
            console.add_line("Success: Encryption layer secured.", "✅")

            console.add_line("Fragmenting data into distributed blocks...", "📦")
            chunks = split_file(encrypted_data)
            for i, chunk in enumerate(chunks):
                with open(os.path.join(LOGS, f"{file_name}_blk{i}.bin"), "wb") as f:
                    f.write(chunk)
            time.sleep(1)
            console.add_line(f"Success: {len(chunks)} blocks distributed to HDFS cluster.", "✅")

            console.add_line("Synchronizing replication factors...", "🧠")
            time.sleep(0.7)
            console.add_line("Node1: Synchronized. Node2: Synchronized.", "💎")
            
            console.add_line("PROCESSED COMPLETE. File is live on Cloud.", "🚀")
            st.session_state['last_uploaded'] = file_name
        else:
            console.render() # Keep existing logs visible

        # Handle Retrieval
        if retrieve_clicked:
            r_console = StatusConsole(key="retrieval")
            r_console.clear()
            r_console.add_line("Requesting blocks from NameNode...", "📡")
            
            retrieved_chunks = []
            i = 0
            while True:
                path = os.path.join(LOGS, f"{file_name}_blk{i}.bin")
                if not os.path.exists(path): break
                with open(path, "rb") as f:
                    retrieved_chunks.append(f.read())
                i += 1
            
            time.sleep(1)
            r_console.add_line(f"Collected {len(retrieved_chunks)} blocks from data nodes.", "✅")

            r_console.add_line("Merging fragments...", "🧩")
            encrypted_full = merge_chunks(retrieved_chunks)
            time.sleep(0.5)

            r_console.add_line("Reversing AES Encryption layer...", "🔓")
            try:
                decrypted_data = decrypt(encrypted_full)
                output_name = new_name if new_name else file_name
                output_path = os.path.join(RECON, output_name)
                with open(output_path, "wb") as f:
                    f.write(decrypted_data)
                
                time.sleep(0.8)
                r_console.add_line("Reconstruction successful. File ready.", "✨")
                
                with open(output_path, "rb") as f:
                    st.download_button(
                        label="⬇️ DOWNLOAD RECONSTRUCTED FILE",
                        data=f,
                        file_name=output_name,
                        use_container_width=True
                    )
            except Exception as e:
                r_console.add_line(f"ERROR: Decryption failed - {str(e)}", "❌")
    else:
        console.render()

# Footer
st.markdown("---")
st.markdown("<p style='text-align: center; color: #484f58; font-size: 0.8rem;'>HDFS Simulation Console v2.0 | Secured by AES-256</p>", unsafe_allow_html=True)
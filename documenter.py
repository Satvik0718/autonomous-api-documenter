import os
import sys
import subprocess
import ollama

# --- CONFIGURATION ---
# Define extensions for full-stack routing files (expand as needed)
SUPPORTED_EXTENSIONS = {'.js', '.ts', '.java', '.py', '.cpp'}
# Skip dependency folders to avoid crashing or scanning useless code
IGNORE_DIRS = {'node_modules', 'venv', '.git', 'target', 'build', '__pycache__'}

def read_source_files(target_dir):
    """Recursively scans the directory and gathers source code content."""
    combined_code = []
    
    print(f"🔍 Scanning directory: {target_dir}...")
    
    for root, dirs, files in os.walk(target_dir):
        # Filter out ignored directories in-place so os.walk skips them entirely
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
        
        for file in files:
            ext = os.path.splitext(file)[1].lower()
            if ext in SUPPORTED_EXTENSIONS:
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        # The strict keyword filter has been removed!
                        # It will now append any supported file it finds.
                        combined_code.append(f"--- File: {file} ---\n{content}\n")
                except Exception as e:
                    print(f"⚠️ Could not read {file}: {e}")
                    
    return "\n".join(combined_code)

def generate_docs(source_code):
    """Sends the aggregated code to the local Ollama instance."""
    system_instruction = (
        "You are an expert technical writer. Review the following backend source code. "
        "Extract every single API endpoint, its HTTP method (GET, POST, PUT, DELETE, etc.), "
        "a description of what it does, and the expected request payload/JSON body if applicable. "
        "Format the output strictly as a clean Markdown specification with clear tables. "
        "Do not include any conversational intro or outro text. Begin immediately with the markdown."
    )
    
    prompt = f"{system_instruction}\n\nHere is the codebase:\n\n{source_code}"
    
    print("🧠 Processing code with local LLM (qwen2.5-coder:7b)... This might take a moment.")
    
    try:
        response = ollama.generate(
            model='llama3.2:3b',
            prompt=prompt
        )
        return response['response']
    except Exception as e:
        print(f"❌ Error communicating with Ollama: {e}. Is Ollama running?")
        sys.exit(1)

def commit_docs(output_file, target_dir):
    """Automatically commits the updated documentation to Git."""
    print("📦 Committing documentation to Git...")
    try:
        # Stage the specific markdown file
        subprocess.run(['git', 'add', 'API_SPECIFICATION.md'], cwd=target_dir, check=True, capture_output=True)
        
        # Commit the change
        commit_message = "docs: auto-update API specification via AI agent"
        subprocess.run(['git', 'commit', '-m', commit_message], cwd=target_dir, check=True, capture_output=True)
        
        print("✅ Documentation automatically committed!")
    except subprocess.CalledProcessError as e:
        # If there are no changes to commit, Git throws an error, which we can safely ignore
        if b"nothing to commit" in e.stdout or b"working tree clean" in e.stdout:
            print("ℹ️ Documentation is already up to date (no changes detected).")
        else:
            print(f"⚠️ Could not auto-commit. Ensure '{target_dir}' is an initialized Git repository.")

def main():
    # Ensure the user provided a target directory
    if len(sys.argv) < 2:
        print("Usage: python documenter.py <path_to_your_backend_project>")
        sys.exit(1)
        
    target_project = sys.argv[1]
    
    if not os.path.exists(target_project):
        print(f"❌ Error: Path '{target_project}' does not exist.")
        sys.exit(1)
        
    # 1. Extract raw code
    raw_code = read_source_files(target_project)
    
    if not raw_code:
        print("❌ No relevant routing or controller files were discovered.")
        sys.exit(1)
        
    # 2. Query Local LLM
    markdown_output = generate_docs(raw_code)
    
    # 3. Save Output
    output_file = os.path.join(target_project, "API_SPECIFICATION.md")
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(markdown_output)
        
    print(f"🎉 Success! Documentation generated completely offline at: {output_file}")
    
    # 4. Auto-Commit to Git
    commit_docs(output_file, target_project)

if __name__ == "__main__":
    main()
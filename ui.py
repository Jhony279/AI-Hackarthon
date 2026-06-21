import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import json
import os
from dotenv import load_dotenv
from google import genai
import threading

load_dotenv()
client = genai.Client(api_key=os.getenv("GENAI_API_KEY"))

class MeshSmootherUI:
    def __init__(self, root):
        self.root = root
        self.root.title("3D Mesh Smoother")
        self.root.geometry("600x700")
        self.root.config(bg="#f0f0f0")
        
        self.mesh_file = None
        self.image_file = None
        self.processing = False
        
        # Title
        title = tk.Label(root, text="3D Mesh Smoother", font=("Arial", 20, "bold"), bg="#f0f0f0")
        title.pack(pady=20)
        
        # Frame for file selection
        frame_files = tk.Frame(root, bg="white", relief=tk.RAISED, bd=1)
        frame_files.pack(padx=20, pady=10, fill=tk.X)
        
        # Mesh file selection
        tk.Label(frame_files, text="Mesh JSON File:", font=("Arial", 10), bg="white").pack(anchor="w", padx=10, pady=5)
        self.mesh_label = tk.Label(frame_files, text="No file selected", font=("Arial", 9), fg="gray", bg="white")
        self.mesh_label.pack(anchor="w", padx=20)
        
        btn_mesh = tk.Button(frame_files, text="Browse Mesh File", command=self.select_mesh_file, 
                                bg="#4CAF50", fg="white", padx=10, pady=5)
        btn_mesh.pack(padx=10, pady=5, fill=tk.X)
        
        # Reference image selection
        tk.Label(frame_files, text="Reference Image:", font=("Arial", 10), bg="white").pack(anchor="w", padx=10, pady=(15, 5))
        self.image_label = tk.Label(frame_files, text="No file selected", font=("Arial", 9), fg="gray", bg="white")
        self.image_label.pack(anchor="w", padx=20)
        
        btn_image = tk.Button(frame_files, text="Browse Reference Image", command=self.select_image_file,
                                bg="#4CAF50", fg="white", padx=10, pady=5)
        btn_image.pack(padx=10, pady=5, fill=tk.X)
        
        # Output file name
        tk.Label(frame_files, text="Output File Name:", font=("Arial", 10), bg="white").pack(anchor="w", padx=10, pady=(15, 5))
        self.output_entry = tk.Entry(frame_files, font=("Arial", 9), width=40)
        self.output_entry.insert(0, "smoothed_mesh.json")
        self.output_entry.pack(padx=10, pady=5, fill=tk.X)
        
        # Processing button
        btn_process = tk.Button(root, text="Start Mesh Smoothing", command=self.process_mesh,
                                bg="#2196F3", fg="white", font=("Arial", 12, "bold"), padx=20, pady=10)
        btn_process.pack(pady=20)
        
        # Status/Output area
        tk.Label(root, text="Status & Output:", font=("Arial", 10, "bold"), bg="#f0f0f0").pack(anchor="w", padx=20)
        
        self.output_text = scrolledtext.ScrolledText(root, height=15, font=("Courier", 9), 
                                                        bg="white", fg="#333")
        self.output_text.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)
        
        # Progress bar simulation
        self.progress_label = tk.Label(root, text="Ready", font=("Arial", 9), bg="#f0f0f0", fg="#666")
        self.progress_label.pack(pady=5)
    
    def select_mesh_file(self):
        file = filedialog.askopenfilename(
            title="Select Mesh JSON File",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if file:
            self.mesh_file = file
            filename = os.path.basename(file)
            self.mesh_label.config(text=f"✓ {filename}", fg="green")
            self.log_message(f"Mesh file selected: {filename}")
    
    def select_image_file(self):
        file = filedialog.askopenfilename(
            title="Select Reference Image",
            filetypes=[("Image files", "*.jpg *.jpeg *.png"), ("All files", "*.*")]
        )
        if file:
            self.image_file = file
            filename = os.path.basename(file)
            self.image_label.config(text=f"✓ {filename}", fg="green")
            self.log_message(f"Reference image selected: {filename}")
    
    def log_message(self, message):
        self.output_text.insert(tk.END, message + "\n")
        self.output_text.see(tk.END)
        self.root.update()
    
    def process_mesh(self):
        if not self.mesh_file:
            messagebox.showerror("Error", "Please select a mesh JSON file")
            return
        if not self.image_file:
            messagebox.showerror("Error", "Please select a reference image")
            return
        
        output_name = self.output_entry.get()
        if not output_name:
            messagebox.showerror("Error", "Please enter an output file name")
            return
        
        # Run processing in a separate thread to avoid freezing UI
        thread = threading.Thread(target=self._process_mesh_thread, args=(output_name,))
        thread.start()
    
    def _process_mesh_thread(self, output_name):
        self.processing = True
        self.output_text.delete(1.0, tk.END)
        self.log_message("Starting mesh smoothing process...\n")
        
        try:
            self.progress_label.config(text="⏳ Loading mesh data...", fg="orange")
            
            # Read mesh file
            with open(self.mesh_file, 'r') as f:
                mesh_data = json.load(f)
            self.log_message(f"✓ Mesh data loaded successfully")
            
            # Read image file
            self.progress_label.config(text="⏳ Loading reference image...", fg="orange")
            with open(self.image_file, "rb") as f:
                image_data = f.read()
            self.log_message(f"✓ Reference image loaded successfully")
            
            # Prepare mesh summary
            mesh_summary = json.dumps(mesh_data, indent=2)
            
            self.progress_label.config(text="⏳ Processing with AI...", fg="orange")
            self.log_message("\n📊 Sending mesh data and reference image to AI...\n")
            
            # Call AI
            prompt = f"""You are a 3D mesh refinement AI. I have a mesh from a cheap 3D scanner with inaccuracies.

Mesh Coordinates Data:
{mesh_summary}

Using the provided reference image as a guide for how the final mesh should look, please:
1. Analyze the current mesh coordinates
2. Identify potential inaccuracies or distortions
3. Smooth the mesh by adjusting coordinates to match the reference image's geometry
4. Maintain the overall structure while reducing noise and artifacts
5. Return the refined mesh coordinates as a valid JSON object with the same structure

IMPORTANT: Return ONLY the corrected JSON data with smoothed coordinates, nothing else."""

            response = client.models.generate_content(
                model="gemini-3.5-flash",
                contents=[
                    prompt,
                    {
                        "type": "image",
                        "source": {
                            "bytes": image_data
                        }
                    }
                ]
            )
            
            self.log_message("✓ AI processing complete\n")
            
            # Extract JSON from response
            self.progress_label.config(text="⏳ Extracting results...", fg="orange")
            response_text = response.text
            
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}') + 1
            
            if start_idx != -1 and end_idx > start_idx:
                json_str = response_text[start_idx:end_idx]
                smoothed_mesh = json.loads(json_str)
                self.log_message("✓ Results extracted successfully")
            else:
                raise Exception("Could not extract JSON from AI response")
            
            # Save output
            self.progress_label.config(text="⏳ Saving smoothed mesh...", fg="orange")
            with open(output_name, 'w') as f:
                json.dump(smoothed_mesh, f, indent=2)
            
            self.log_message(f"\n✓ Smoothed mesh saved to: {output_name}")
            self.log_message("\n" + "="*50)
            self.log_message("✅ MESH SMOOTHING COMPLETE!")
            self.log_message("="*50)
            
            self.progress_label.config(text="✅ Complete!", fg="green")
            messagebox.showinfo("Success", f"Mesh smoothing completed!\n\nOutput saved to: {output_name}")
            
        except Exception as e:
            self.log_message(f"\n❌ Error: {str(e)}")
            self.progress_label.config(text="❌ Error occurred", fg="red")
            messagebox.showerror("Error", f"An error occurred:\n{str(e)}")
        
        finally:
            self.processing = False

if __name__ == "__main__":
    root = tk.Tk()
    app = MeshSmootherUI(root)
    root.mainloop()

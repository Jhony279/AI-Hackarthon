import os
import json
from dotenv import load_dotenv

load_dotenv()

from google import genai

client = genai.Client(api_key=os.getenv("GENAI_API_KEY"))

# File paths
MESH_JSON_FILE = "mesh_coordinates.json"
REFERENCE_IMAGE = "reference.jpg"  # Image showing how the mesh should look
OUTPUT_JSON_FILE = "smoothed_mesh.json"

def read_mesh_json(filename):
    """Read mesh coordinates from JSON file"""
    try:
        with open(filename, 'r') as file:
            data = json.load(file)
        return data
    except FileNotFoundError:
        print(f"Error: {filename} not found")
        return None

def upload_image_to_api(image_path):
    """Upload reference image to Gemini API"""
    try:
        with open(image_path, "rb") as image_file:
            image_data = image_file.read()
        return image_data
    except FileNotFoundError:
        print(f"Error: {image_path} not found")
        return None

def smooth_mesh(mesh_data, reference_image_data):
    """Use AI to smooth mesh coordinates based on reference image"""
    
    # Prepare the prompt with mesh data
    mesh_summary = json.dumps(mesh_data, indent=2)
    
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

    # Send to Gemini with reference image
    response = client.models.generate_content(
        model="gemini-3.5-flash",
        contents=[
            prompt,
            {
                "type": "image",
                "source": {
                    "bytes": reference_image_data
                }
            }
        ]
    )
    
    return response.text

def extract_json_from_response(response_text):
    """Extract JSON from AI response"""
    try:
        # Find JSON in response (handles cases where AI adds extra text)
        start_idx = response_text.find('{')
        end_idx = response_text.rfind('}') + 1
        
        if start_idx != -1 and end_idx > start_idx:
            json_str = response_text[start_idx:end_idx]
            return json.loads(json_str)
        else:
            print("Could not find JSON in response")
            return None
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON: {e}")
        return None

def save_smoothed_mesh(data, output_filename):
    """Save smoothed mesh to JSON file"""
    try:
        with open(output_filename, 'w') as file:
            json.dump(data, file, indent=2)
        print(f"Smoothed mesh saved to {output_filename}")
    except Exception as e:
        print(f"Error saving file: {e}")

# Main execution
print("Reading mesh data...")
mesh_data = read_mesh_json(MESH_JSON_FILE)

if mesh_data:
    print("Loading reference image...")
    reference_image = upload_image_to_api(REFERENCE_IMAGE)
    
    if reference_image:
        print("Processing mesh with AI...")
        response = smooth_mesh(mesh_data, reference_image)
        
        print("Extracting smoothed coordinates...")
        smoothed_mesh = extract_json_from_response(response)
        
        if smoothed_mesh:
            print("Saving smoothed mesh...")
            save_smoothed_mesh(smoothed_mesh, OUTPUT_JSON_FILE)
            print("✓ Mesh smoothing complete!")
        else:
            print("Failed to extract corrected mesh from AI response")
    else:
        print("Reference image not found")
else:
    print("Mesh data not found")
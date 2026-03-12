import os
import pythoncom
from flask import Flask, render_template, request, send_file, jsonify
from src.graph import workflow

app = Flask(__name__)
OUTPUT_DIR = "generated_docs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate_document():
    data = request.json
    topic = data.get('topic')
    format_choice = data.get('format_choice', 'docx')

    if not topic:
        return jsonify({"error": "Please provide a topic."}), 400

    pythoncom.CoInitialize()

    try:
        # Pass the format choice directly into the topic prompt for the planner
        enhanced_topic = f"{topic}\nOUTPUT FORMAT: {format_choice}"
        
        result = workflow.invoke({
            "topic": enhanced_topic,
            "needs_research": False,
            "queries": [],
            "evidence": [],
            "plan": None,
            "sections": [],
            "merged_md": "",
            "final_text": "",
            "output_file": ""
        })
        print(result)
        output_filename = result.get("output_file")
        if not output_filename or not os.path.exists(output_filename):
            return jsonify({"error": "File generation failed."}), 500

        new_filepath = os.path.join(OUTPUT_DIR, os.path.basename(output_filename))
        os.rename(output_filename, new_filepath)

        return send_file(new_filepath, as_attachment=True)
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        pythoncom.CoUninitialize()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
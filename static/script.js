let generatedBlob = null;
let generatedName = "";

async function generateDocument() {
    const btn = document.getElementById('generateBtn');
    const topic = document.getElementById('topic').value.trim();
    const format = document.getElementById('format').value;
    const status = document.getElementById('statusMessage');
    const resultCard = document.getElementById('resultCard');
    const fileNameDisplay = document.getElementById('fileNameDisplay');

    if (!topic) return alert("Enter a prompt first!");

    // --- FIX DOUBLE SUBMIT: Disable UI ---
    btn.disabled = true;
    status.classList.remove('hidden');
    resultCard.classList.add('hidden');

    try {
        const response = await fetch('/generate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ topic: topic, format_choice: format })
        });

        if (!response.ok) throw new Error("Server error");

        // --- Store file data in memory ---
        generatedBlob = await response.blob();
        generatedName = `Report_${new Date().getTime()}.${format}`;

        // --- Show Result Card instead of Auto-download ---
        fileNameDisplay.innerText = generatedName;
        resultCard.classList.remove('hidden');
        status.classList.add('hidden');

    } catch (error) {
        alert("Generation failed. Check console.");
        console.error(error);
    } finally {
        btn.disabled = false;
    }
}

// Handle the manual download click
document.getElementById('downloadBtn').addEventListener('click', () => {
    if (!generatedBlob) return;

    const url = window.URL.createObjectURL(generatedBlob);
    const link = document.createElement('a');
    link.href = url;
    link.download = generatedName; // Forces save to Downloads folder
    document.body.appendChild(link);
    link.click();
    
    // Cleanup
    document.body.removeChild(link);
    window.URL.revokeObjectURL(url);
});
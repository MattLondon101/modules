// Collect all URLs from the <a> tags on the page
const links = [...document.querySelectorAll('a')];
const urls = links.map(link => link.href);
console.log(`Collected ${urls.length} URLs.`);

// Function to make fetch requests and return the response
async function fetchAndSaveResponse(url) {
    try {
        const response = await fetch(url);
        if (!response.ok) {
            throw new Error(`Failed to fetch ${url}: ${response.statusText}`);
        }
        const text = await response.text();
        console.log(`Fetched ${url}: Success`);  // Simple log instead of printing large data
        return { url, content: text.substring(0, 100) };  // Returning the first 100 characters
    } catch (error) {
        console.error(`Error fetching ${url}:`, error);
        return { url, content: `Error: ${error.message}` };
    }
}

// Function to process all URLs with controlled concurrency
async function processUrls(urls, concurrency = 5) {
    const results = [];
    let index = 0;
    
    // Processing URLs with controlled concurrency
    async function worker() {
        while (index < urls.length) {
            const currentIndex = index++;
            const url = urls[currentIndex];
            const result = await fetchAndSaveResponse(url);
            results.push(result);
        }
    }
    
    // Create a pool of workers based on the concurrency level
    const workers = Array.from({ length: concurrency }, worker);
    await Promise.all(workers);
    
    return results;
}

// Main execution
(async () => {
    // Fetch all URLs with concurrency management
    const responses = await processUrls(urls, 5);  // Adjust concurrency level as needed
    
    // Optional: Saving the responses to a JSON file
    const blob = new Blob([JSON.stringify(responses, null, 2)], { type: 'application/json' });
    const downloadLink = document.createElement('a');
    downloadLink.href = URL.createObjectURL(blob);
    downloadLink.download = 'responses.json';
    document.body.appendChild(downloadLink);
    downloadLink.click();
    document.body.removeChild(downloadLink);

    console.log('All fetch operations completed and responses saved.');
})();

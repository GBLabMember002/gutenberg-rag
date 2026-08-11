document.addEventListener("DOMContentLoaded", function() {
    var chatWrapper = document.getElementById("chat-wrapper");
    
    // Function to scroll to the bottom of the chat container
    function scrollToBottom() {
        chatWrapper.scrollTop = chatWrapper.scrollHeight;
    }

    // Scroll to bottom when the page loads
    scrollToBottom();

    // Scroll to bottom after adding a new message
    var chatForm = document.getElementById("chat-form");
    chatForm.addEventListener("submit", function(event) {
        // Scroll to bottom before the form submission
        scrollToBottom();
    });

    // Observe changes in the chat container
    var observer = new MutationObserver(function(mutations) {
        mutations.forEach(function(mutation) {
            if (mutation.addedNodes && mutation.addedNodes.length > 0) {
                scrollToBottom();
            }
        });
    });

    observer.observe(chatWrapper, { childList: true, subtree: true });
});

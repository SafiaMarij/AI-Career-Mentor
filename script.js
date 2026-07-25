function openModal() {
  document.getElementById("learnMoreModal").style.display = "flex";
}

function closeModal() {
  document.getElementById("learnMoreModal").style.display = "none";
}

// Close when clicking outside the box
window.onclick = function(event) {
  const modal = document.getElementById("learnMoreModal");
  if (event.target === modal) {
    modal.style.display = "none";
  }
};
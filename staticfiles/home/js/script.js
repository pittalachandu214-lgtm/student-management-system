
document.addEventListener("DOMContentLoaded", function () {

    // Student photo preview
    const photoInput = document.querySelector('input[name="photo"]');
    const preview = document.getElementById("photo-preview");

    if (photoInput && preview) {
        photoInput.addEventListener("change", function () {

            const file = this.files[0];

            if (!file) {
                preview.style.display = "none";
                preview.removeAttribute("src");
                return;
            }

            if (!file.type.startsWith("image/")) {
                alert("Please select a valid image.");
                this.value = "";
                preview.style.display = "none";
                return;
            }

            if (file.size > 5 * 1024 * 1024) {
                alert("Image size must be below 5 MB.");
                this.value = "";
                preview.style.display = "none";
                return;
            }

            preview.src = URL.createObjectURL(file);
            preview.style.display = "block";
        });
    }

    // Confirm delete action
    const deleteForms = document.querySelectorAll(".delete-form");

    deleteForms.forEach(function (form) {
        form.addEventListener("submit", function (event) {
            if (!confirm("Are you sure you want to delete this record?")) {
                event.preventDefault();
            }
        });
    });

});

document.addEventListener("DOMContentLoaded", function () {
    const dropZone = document.getElementById("dropZone");
    const fileInput = document.getElementById("fileInput");
    const selectedFileList = document.getElementById("selectedFileList");

    if (!dropZone || !fileInput || !selectedFileList) {
        return;
    }

    function isPythonFile(file) {
        return file.name.toLowerCase().endsWith(".py");
    }

    function updateSelectedFiles(files) {
        selectedFileList.innerHTML = "";

        if (!files || files.length === 0) {
            selectedFileList.innerHTML = '<li class="placeholder">Faile pole veel valitud.</li>';
            return;
        }

        Array.from(files).forEach(file => {
            const li = document.createElement("li");

            if (isPythonFile(file)) {
                li.textContent = `${file.name} — valmis üleslaadimiseks`;
            } else {
                li.textContent = `${file.name} — ei sobi, lubatud on ainult .py failid`;
                li.classList.add("file-error");
            }

            selectedFileList.appendChild(li);
        });
    }

    function filterPythonFiles(fileList) {
        const dataTransfer = new DataTransfer();

        Array.from(fileList).forEach(file => {
            if (isPythonFile(file)) {
                dataTransfer.items.add(file);
            }
        });

        return dataTransfer.files;
    }

    fileInput.addEventListener("change", function () {
        fileInput.files = filterPythonFiles(fileInput.files);
        updateSelectedFiles(fileInput.files);
    });

    dropZone.addEventListener("dragover", function (e) {
        e.preventDefault();
        dropZone.classList.add("dragover");
    });

    dropZone.addEventListener("dragleave", function () {
        dropZone.classList.remove("dragover");
    });

    dropZone.addEventListener("drop", function (e) {
        e.preventDefault();
        dropZone.classList.remove("dragover");

        fileInput.files = filterPythonFiles(e.dataTransfer.files);
        updateSelectedFiles(fileInput.files);
    });
});

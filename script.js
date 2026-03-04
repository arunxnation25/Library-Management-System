// ===============================
// DELETE CONFIRMATION
// ===============================
function confirmDelete(url) {
    if (confirm("Are you sure you want to delete this record?")) {
        window.location.href = url;
    }
}

// ===============================
// SEARCH FILTER (Books / Students)
// ===============================
function searchTable(inputId, tableId) {
    let input = document.getElementById(inputId);
    let filter = input.value.toLowerCase();
    let table = document.getElementById(tableId);
    let tr = table.getElementsByTagName("tr");

    for (let i = 1; i < tr.length; i++) {
        let rowText = tr[i].textContent.toLowerCase();
        if (rowText.includes(filter)) {
            tr[i].style.display = "";
        } else {
            tr[i].style.display = "none";
        }
    }
}

// ===============================
// AUTO HIDE ALERT
// ===============================
setTimeout(function () {
    let alert = document.getElementById("alertBox");
    if (alert) {
        alert.style.display = "none";
    }
}, 3000);

// ===============================
// SIDEBAR TOGGLE (Optional)
// ===============================
function toggleSidebar() {
    document.querySelector(".sidebar").classList.toggle("collapsed");
}

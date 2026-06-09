<<<<<<< HEAD
 const searchInput =
        document.getElementById("searchInput");

        searchInput.addEventListener(
        "keyup",

        function(){

            const filter =
            searchInput.value.toLowerCase();

            const rows =
            document.querySelectorAll(
            "#stockTable tbody tr"
            );

            rows.forEach(row => {

                const text =
                row.textContent
                .toLowerCase();

                row.style.display =
                text.includes(filter)
                ? ""
                : "none";

            });

=======
 const searchInput =
        document.getElementById("searchInput");

        searchInput.addEventListener(
        "keyup",

        function(){

            const filter =
            searchInput.value.toLowerCase();

            const rows =
            document.querySelectorAll(
            "#stockTable tbody tr"
            );

            rows.forEach(row => {

                const text =
                row.textContent
                .toLowerCase();

                row.style.display =
                text.includes(filter)
                ? ""
                : "none";

            });

>>>>>>> 0c5f50586eb9232c2827a47d290b9af75f69f1c6
        });
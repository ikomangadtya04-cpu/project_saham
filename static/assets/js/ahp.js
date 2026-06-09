<<<<<<< HEAD
const comparisons = [

    ["Risiko", "Return"],
    ["Dividend Yield", "Return"],
    ["Stabilitas", "Return"],
    ["Dividend Yield", "Risiko"],
    ["Stabilitas", "Risiko"],
    ["Stabilitas", "Dividend Yield"]

];

let currentStep = 0;

const slider =
document.getElementById("ahpSlider");

const title =
document.getElementById("questionTitle");

const left =
document.getElementById("leftLabel");

const right =
document.getElementById("rightLabel");

const preview =
document.getElementById("previewText");

const stepNow =
document.getElementById("stepNow");

const progressFill =
document.getElementById("progressFill");

const nextBtn =
document.getElementById("nextBtn");

const prevBtn =
document.getElementById("prevBtn");

/* =========================
   MAPPING KRITERIA
========================= */
const mapping = {

    "Return": 1,
    "Risiko": 2,
    "Dividend Yield": 3,
    "Stabilitas": 4

};

/* =========================
   UPDATE UI
========================= */
function updateUI(){

    let pair =
    comparisons[currentStep];

    left.innerText =
    pair[0];

    right.innerText =
    pair[1];

    title.innerText =
    pair[1] + " vs " + pair[0];

    stepNow.innerText =
    currentStep + 1;

    progressFill.style.width =
    ((currentStep + 1) / 6 * 100)
    + "%";

    updatePreview();
}

/* =========================
   UPDATE PREVIEW
========================= */
function updatePreview(){

    let value =
    slider.value;

    let pair =
    comparisons[currentStep];

    preview.innerHTML =
    `
    <strong>Pilihan Anda:</strong><br>

    ${pair[1]}
    <strong>${value}x</strong>

    lebih penting dibanding
    ${pair[0]}
    `;
}

/* =========================
   EVENT SLIDER
========================= */
slider.addEventListener(
    "input",
    updatePreview
);

/* =========================
   SIMPAN DATABASE
========================= */
async function simpanPerbandingan(){

    try{

        let pair =
        comparisons[currentStep];

        let value =
        slider.value;

        const response =
        await fetch(

            "/api/perbandingan",

            {

                method: "POST",

                headers: {
                    "Content-Type":
                    "application/json"
                },

                body: JSON.stringify({

                    id_kriteria_1:
                    mapping[pair[0]],

                    id_kriteria_2:
                    mapping[pair[1]],

                    nilai: value

                })

            }

        );

        const result =
        await response.json();

        console.log(result);

        if(!response.ok){

            alert(result.message);

            return false;
        }

        return true;

    }catch(error){

        console.log(error);

        alert(
            "Gagal menyimpan data!"
        );

        return false;
    }
}

/* =========================
   NEXT BUTTON
========================= */
nextBtn.addEventListener(

    "click",

    async function(){

        const berhasil =
        await simpanPerbandingan();

        if(!berhasil){
            return;
        }

        if(currentStep < 5){

            currentStep++;

            updateUI();

        }else{

            alert(
                "Perbandingan berhasil disimpan!"
            );

            window.location.href =
            hasilURL;
        }

    }

);

/* =========================
   PREV BUTTON
========================= */
prevBtn.addEventListener(

    "click",

    function(){

        if(currentStep > 0){

            currentStep--;

            updateUI();

        }

    }

);

/* =========================
   INITIAL LOAD
========================= */
=======
const comparisons = [

    ["Risiko", "Return"],
    ["Dividend Yield", "Return"],
    ["Stabilitas", "Return"],
    ["Dividend Yield", "Risiko"],
    ["Stabilitas", "Risiko"],
    ["Stabilitas", "Dividend Yield"]

];

let currentStep = 0;

const slider =
document.getElementById("ahpSlider");

const title =
document.getElementById("questionTitle");

const left =
document.getElementById("leftLabel");

const right =
document.getElementById("rightLabel");

const preview =
document.getElementById("previewText");

const stepNow =
document.getElementById("stepNow");

const progressFill =
document.getElementById("progressFill");

const nextBtn =
document.getElementById("nextBtn");

const prevBtn =
document.getElementById("prevBtn");

/* =========================
   MAPPING KRITERIA
========================= */
const mapping = {

    "Return": 1,
    "Risiko": 2,
    "Dividend Yield": 3,
    "Stabilitas": 4

};

/* =========================
   UPDATE UI
========================= */
function updateUI(){

    let pair =
    comparisons[currentStep];

    left.innerText =
    pair[0];

    right.innerText =
    pair[1];

    title.innerText =
    pair[1] + " vs " + pair[0];

    stepNow.innerText =
    currentStep + 1;

    progressFill.style.width =
    ((currentStep + 1) / 6 * 100)
    + "%";

    updatePreview();
}

/* =========================
   UPDATE PREVIEW
========================= */
function updatePreview(){

    let value =
    slider.value;

    let pair =
    comparisons[currentStep];

    preview.innerHTML =
    `
    <strong>Pilihan Anda:</strong><br>

    ${pair[1]}
    <strong>${value}x</strong>

    lebih penting dibanding
    ${pair[0]}
    `;
}

/* =========================
   EVENT SLIDER
========================= */
slider.addEventListener(
    "input",
    updatePreview
);

/* =========================
   SIMPAN DATABASE
========================= */
async function simpanPerbandingan(){

    try{

        let pair =
        comparisons[currentStep];

        let value =
        slider.value;

        const response =
        await fetch(

            "/api/perbandingan",

            {

                method: "POST",

                headers: {
                    "Content-Type":
                    "application/json"
                },

                body: JSON.stringify({

                    id_kriteria_1:
                    mapping[pair[0]],

                    id_kriteria_2:
                    mapping[pair[1]],

                    nilai: value

                })

            }

        );

        const result =
        await response.json();

        console.log(result);

        if(!response.ok){

            alert(result.message);

            return false;
        }

        return true;

    }catch(error){

        console.log(error);

        alert(
            "Gagal menyimpan data!"
        );

        return false;
    }
}

/* =========================
   NEXT BUTTON
========================= */
nextBtn.addEventListener(

    "click",

    async function(){

        const berhasil =
        await simpanPerbandingan();

        if(!berhasil){
            return;
        }

        if(currentStep < 5){

            currentStep++;

            updateUI();

        }else{

            alert(
                "Perbandingan berhasil disimpan!"
            );

            window.location.href =
            hasilURL;
        }

    }

);

/* =========================
   PREV BUTTON
========================= */
prevBtn.addEventListener(

    "click",

    function(){

        if(currentStep > 0){

            currentStep--;

            updateUI();

        }

    }

);

/* =========================
   INITIAL LOAD
========================= */
>>>>>>> 0c5f50586eb9232c2827a47d290b9af75f69f1c6
updateUI();
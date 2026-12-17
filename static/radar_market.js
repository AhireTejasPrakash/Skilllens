document.addEventListener("DOMContentLoaded", function () {

let radarChart = null;

function drawRadar(labels, values){

    const radarCanvas = document.getElementById("resumeRadar");
    if(!radarCanvas) return;

    const ctx = radarCanvas.getContext("2d");

    if(radarChart){
        radarChart.destroy();
    }

    radarChart = new Chart(ctx, {
        type: "radar",
        data: {
            labels: labels,
            datasets: [{
                label: "Market Skill Alignment",
                data: values,
                backgroundColor: "rgba(249,115,22,0.2)",
                borderColor: "#f97316",
                borderWidth: 2,
                pointBackgroundColor: "#f97316"
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio:false,
            scales: {
                r: {
                    min: 0,
                    max: 100,
                    ticks: { stepSize:20 }
                }
            }
        }
    });
}

/////////////////////////////////////////////////
// MARKET RESULT DATA
/////////////////////////////////////////////////

const marketResults = JSON.parse(sessionStorage.getItem("marketResults"));

if(marketResults && marketResults.length){

    const best = marketResults[0];

    const labels = [
        ...(best.matchedSkills || []),
        ...(best.missingSkills || [])
    ].slice(0,6);

    const values = labels.map(skill =>
        best.matchedSkills.includes(skill) ? 90 : 40
    );

    drawRadar(labels, values);
}

});


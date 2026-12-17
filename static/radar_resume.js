document.addEventListener("DOMContentLoaded", function () {

const jobData = JSON.parse(sessionStorage.getItem("jobResults"));

if(!jobData) return;

const labels = [
    ...(jobData.matchingSkills || []),
    ...(jobData.missingSkills || [])
].slice(0,6);

const values = labels.map(skill =>
    jobData.matchingSkills.includes(skill) ? 100 : 30
);

const radarCanvas = document.getElementById("resumeRadar");

if(!radarCanvas) return;

new Chart(radarCanvas, {
    type: "radar",
    data: {
        labels: labels,
        datasets: [{
            label: "Resume Skill Alignment",
            data: values,
            backgroundColor: "rgba(249,115,22,0.2)",
            borderColor: "#f97316",
            borderWidth: 2
        }]
    },
    options:{
        responsive:true,
        maintainAspectRatio:false,
        scales:{
            r:{
                min:0,
                max:100,
                ticks:{stepSize:20}
            }
        }
    }
});

});
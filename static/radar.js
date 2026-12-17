/**
 * Universal Radar Chart for SkillLens
 * Supports both Market Analysis and Job Analyzer results
 */

document.addEventListener("DOMContentLoaded", function () {
    let radarChart = null;

    function drawRadar(labels, values, title = "Skill Alignment") {
        const radarCanvas = document.getElementById("resumeRadar");
        if (!radarCanvas) return;

        const ctx = radarCanvas.getContext("2d");

        // Destroy existing chart
        if (radarChart) {
            radarChart.destroy();
        }

        radarChart = new Chart(ctx, {
            type: "radar",
            data: {
                labels: labels,
                datasets: [{
                    label: title,
                    data: values,
                    backgroundColor: "rgba(249, 115, 22, 0.2)",
                    borderColor: "#f97316",
                    borderWidth: 2,
                    pointBackgroundColor: "#f97316",
                    pointBorderColor: "#fff",
                    pointBorderWidth: 2,
                    pointHoverBackgroundColor: "#f97316",
                    pointHoverBorderColor: "#fff"
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    r: {
                        min: 0,
                        max: 100,
                        ticks: { stepSize: 20 },
                        grid: {
                            color: "rgba(249, 115, 22, 0.1)"
                        },
                        pointLabels: {
                            font: {
                                size: 12
                            }
                        }
                    }
                },
                plugins: {
                    legend: {
                        labels: {
                            font: {
                                size: 14,
                                family: "'Inter', sans-serif"
                            },
                            color: "#0f172a"
                        }
                    }
                }
            }
        });
    }

    // Try Market Results first (results.html)
    const marketResults = JSON.parse(sessionStorage.getItem("marketResults"));
    if (marketResults && marketResults.length) {
        const best = marketResults[0];
        const labels = [
            ...(best.matchedSkills || []),
            ...(best.missingSkills || [])
        ].slice(0, 6);

        const values = labels.map(skill =>
            best.matchedSkills.includes(skill) ? 90 : 40
        );

        drawRadar(labels, values, "Market Skill Alignment");
        return;
    }

    // Fallback to Job Results (job-results.html or job_analyzer.html)
    const jobData = JSON.parse(sessionStorage.getItem("jobResults"));
    if (jobData) {
        const labels = [
            ...(jobData.matchingSkills || []),
            ...(jobData.missingSkills || [])
        ].slice(0, 6);

        const values = labels.map(skill =>
            jobData.matchingSkills.includes(skill) ? 100 : 30
        );

        drawRadar(labels, values, "Resume Skill Alignment");
        return;
    }
});


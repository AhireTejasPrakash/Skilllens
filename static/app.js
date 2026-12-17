document.addEventListener("DOMContentLoaded", function () {

    console.log("SkillLens JS Loaded");



    // ================= TECH DOMAIN AUTO FILL =================

const techDomains = document.querySelectorAll(".tech-domain");
const skillsInput = document.getElementById("skills-input");


techDomains.forEach(domain => {

    domain.addEventListener("click", function () {

        this.classList.toggle("active");

        const domainSkills = this.getAttribute("data-skills")
            .split(",")
            .map(s => s.trim());

        sessionStorage.setItem("selectedDomainSkills", this.getAttribute("data-skills"));

        let currentSkills = skillsInput.value
            .split(",")
            .map(s => s.trim())
            .filter(s => s.length > 0);

        if (this.classList.contains("active")) {

            domainSkills.forEach(skill => {
                if (!currentSkills.includes(skill)) {
                    currentSkills.push(skill);
                }
            });

        } else {

            currentSkills = currentSkills.filter(skill =>
                !domainSkills.includes(skill)
            );
        }

        skillsInput.value = currentSkills.join(", ");

    });

});


  // ================= SOFT SKILL TOGGLE =================
document.querySelectorAll(".skill-tag:not(.tech-domain)").forEach(tag => {
    tag.addEventListener("click", function () {
        this.classList.toggle("active");
    });
});
    // ================= MARKET ANALYSIS =================

    const analyzeBtn = document.getElementById("analyze-btn");

    if (analyzeBtn) {

        analyzeBtn.addEventListener("click", async function () {

            const skillsInput = document.getElementById("skills-input")?.value.trim() || "";

            const technical = skillsInput
                .split(",")
                .map(s => s.trim().toLowerCase())
                .filter(s => s.length > 0);

            const soft = [];
            document.querySelectorAll(".skill-tag.active").forEach(tag => {
                if (!tag.classList.contains("tech-domain")) {
                    soft.push(tag.innerText.toLowerCase());
                }
            });

            const allSkills = [...technical, ...soft];

            if (!allSkills.length && skillsInput === "") {
                alert("Please enter or select skills.");
                return;
            }

            try {
               
                const activeDomain = document.querySelector(".tech-domain.active");
if(activeDomain){
    sessionStorage.setItem("selectedDomainSkills", activeDomain.getAttribute("data-skills"));
}
                const response = await fetch("/analyze-market", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ skills: allSkills })
                });

                const data = await response.json();

                if (!data.results || !data.results.length) {
                    alert("No results found.");
                    return;
                }

                sessionStorage.setItem("marketResults", JSON.stringify(data.results));
                window.location.href = "/results";

            } catch (error) {
                console.error("Market Analysis Error:", error);
                alert("Analysis failed. Please check backend.");
            }
        });
    }

// ================= FLOATING CHAT =================

const floatingBtn = document.getElementById("floating-send-btn");

if (floatingBtn) {

    floatingBtn.addEventListener("click", async function () {

        const input = document.getElementById("floating-chat-input");
        const message = input.value.trim();

        if (!message) return;

        const container = document.getElementById("chat-body");

        // Show user message immediately
        container.innerHTML += `
            <div class="mb-2 text-right">
                <span class="bg-orange-100 px-3 py-1 rounded-lg text-sm inline-block">
                    ${message}
                </span>
            </div>
        `;

        try {

            const response = await fetch("/chat", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ message })
            });

            const data = await response.json();

            container.innerHTML += `
                <div class="mb-3">
                    <span class="bg-gray-200 px-3 py-1 rounded-lg text-sm inline-block">
                        ${data.reply}
                    </span>
                </div>
            `;

        } catch (error) {
            container.innerHTML += `
                <div class="text-red-500 text-sm">
                    Error connecting to assistant.
                </div>
            `;
        }

        container.scrollTop = container.scrollHeight;
        input.value = "";
    });
}

function toggleChat() {
    const body = document.getElementById("chat-body");
    if (body) {
        body.classList.toggle("hidden");
    }
}



// ================= RESUME VS JOB ANALYZER =================

const analyzeJobBtn = document.getElementById("analyze-job-btn");

if (analyzeJobBtn) {

    analyzeJobBtn.addEventListener("click", async function () {

        const resumeFile = document.getElementById("resume-file").files[0];
        const jobFile = document.getElementById("job-file").files[0];

        if (!resumeFile || !jobFile) {
            alert("Please upload both Resume and Job Description.");
            return;
        }

        const formData = new FormData();
        formData.append("resume", resumeFile);
        formData.append("job", jobFile);

        document.getElementById("loading-spinner").classList.remove("hidden");

        try {

            const response = await fetch("/analyze-job", {
                method: "POST",
                body: formData
            });

            const data = await response.json();

            if (data.error) {
                alert(data.error);
                return;
            }

            // Save result
            sessionStorage.setItem("jobResults", JSON.stringify(data));

            document.getElementById("loading-spinner").classList.add("hidden");

            // Go to results page
            window.location.href = "/job-results";

        } catch (error) {

            console.error("Resume Analyzer Error:", error);
            alert("Analysis failed. Please check backend.");

        }

    });

}
// ================= JOB RESULTS PAGE =================

// ================= JOB RESULTS PAGE =================
const jobData = JSON.parse(sessionStorage.getItem("jobResults"));

if (jobData) {

    // ================= SCORES =================

    const matchScore = document.getElementById("match-score");
    const atsScore = document.getElementById("ats-score");
    const keywordScore = document.getElementById("keyword-score");
    const lengthScore = document.getElementById("length-score");
    const coverageScore = document.getElementById("coverage-score");
    const wordCount = document.getElementById("word-count");

    if (matchScore) matchScore.innerText = jobData.matchScore + "%";

    if (atsScore && jobData.ats)
        atsScore.innerText = jobData.ats.atsScore + "%";

    if (keywordScore && jobData.ats)
        keywordScore.innerText = jobData.ats.keywordScore;

    if (lengthScore && jobData.ats)
        lengthScore.innerText = jobData.ats.lengthScore;

    if (coverageScore && jobData.ats)
        coverageScore.innerText = jobData.ats.skillCoverage;

    if (wordCount && jobData.ats)
        wordCount.innerText = jobData.ats.wordCount;


    // ================= MATCHING SKILLS =================

    const matchContainer = document.getElementById("matching-skills");
    if (matchContainer && jobData.matchingSkills) {

        matchContainer.innerHTML = "";

        jobData.matchingSkills.forEach(skill => {
            matchContainer.innerHTML += `
                <span class="px-3 py-1 bg-green-100 text-green-700 rounded-full text-sm">
                    ${skill}
                </span>
            `;
        });
    }


    // ================= MISSING SKILLS =================

    const missingContainer = document.getElementById("missing-skills");
    if (missingContainer && jobData.missingSkills) {

        missingContainer.innerHTML = "";

        jobData.missingSkills.forEach(skill => {
            missingContainer.innerHTML += `
                <span class="px-3 py-1 bg-red-100 text-red-700 rounded-full text-sm">
                    ${skill}
                </span>
            `;
        });
    }

}

 // ================= CAREER PREDICTIONS =================

const careerContainer = document.getElementById("career-predictions");

if (careerContainer && jobData.careerPredictions) {

    careerContainer.innerHTML = "";

    jobData.careerPredictions.forEach(role => {

        careerContainer.innerHTML += `
        <span class="px-3 py-1 bg-blue-100 text-blue-700 rounded-full text-sm">
            ${role}
        </span>
        `;
    });
}

// ================= RESULTS PAGE =================

    const cardsContainer = document.getElementById("career-cards");

    if (cardsContainer) {

        const results = JSON.parse(sessionStorage.getItem("marketResults")) || [];
        if (!results.length) return;

        const best = results[0];

        // ---------- RESULT CARDS ----------
results.forEach(role => {

    cardsContainer.innerHTML += `
 <div class="bg-white p-6 rounded-xl shadow border hover:shadow-lg transition space-y-4">

    <div class="flex items-center justify-between">

        <div>
            <h3 class="text-lg font-semibold text-blue-700">
                ${role.role}
            </h3>

        <p class="text-md mt-2  text-gray-800">
Salary: ₹${Number(role.salary).toLocaleString('en-IN')}
</p>
        </div>

        <div class="relative w-20 h-20">
            <svg class="w-20 h-20 transform -rotate-90">
                <circle cx="40" cy="40" r="35"
                        stroke="#e5e7eb"
                        stroke-width="8"
                        fill="transparent"/>
                <circle cx="40" cy="40" r="35"
                        stroke="#f97316"
                        stroke-width="8"
                        fill="transparent"
                        stroke-dasharray="${2 * Math.PI * 35}"
                        stroke-dashoffset="${2 * Math.PI * 35 * (1 - role.matchScore/100)}"
                        stroke-linecap="round"/>
            </svg>

            <div class="absolute inset-0 flex items-center justify-center text-sm font-semibold">
                ${role.matchScore}%
            </div>
        </div>

    </div>

    <div class="text-md text-gray-600 space-y-1">

        <p>
        🔥 ${Number(role.jobCount).toLocaleString()} open jobs right now
        </p>

        <p class="text-green-600 font-medium">
        📈 Demand growing +${role.growth}%
        </p>

    </div>

    <div class="text-right pt-2 ">
            <div class="mt-4 text-md text-blue-600 flex gap-4 justify-end">

    <a href="${role.linkedin}" target="_blank"
       class="hover:underline">
       LinkedIn
    </a>

    <a href="${role.indeed}" target="_blank"
       class="hover:underline">
       Indeed
    </a>

    <a href="${role.naukri}" target="_blank"
       class="hover:underline">
       Naukri
    </a>

</div>
    </div>

</div>
    `;
});

        // ---------- SKILL GAP ----------
        const acquired = document.getElementById("acquired-skills-container");
        const missing = document.getElementById("missing-skills-container");

        if (acquired && best.matchedSkills) {
            best.matchedSkills.forEach(skill => {
                acquired.innerHTML += `
                    <span class="px-3 py-1 bg-green-100 text-green-700 rounded-full text-sm">
                        ${skill}
                    </span>
                `;
            });
        }

        if (missing && best.missingSkills) {
            best.missingSkills.forEach(skill => {
                missing.innerHTML += `
                    <span class="px-3 py-1 bg-red-100 text-red-700 rounded-full text-sm">
                        ${skill}
                    </span>
                `;
            });
        }

        // ---------- STRUCTURED ROADMAP ----------
        // ================= SAFE STRUCTURED ROADMAP =================
const roadmapContainer = document.getElementById("roadmap-container");

if (roadmapContainer && best && best.roadmap) {

    roadmapContainer.innerHTML = "";

    best.roadmap.forEach(step => {

        roadmapContainer.innerHTML += `
        <div class="p-6 border rounded-xl bg-white shadow-md space-y-4">

            <div class="flex justify-between">
                <span class="text-xs bg-slate-900 text-white px-3 py-1 rounded-full">
                    ${step.phase}
                </span>

                <span class="text-xs text-gray-500">
                    ${step.difficulty}
                </span>
            </div>

            <h4 class="font-semibold text-lg text-blue-600">
                Week ${step.week}: ${step.skill}
            </h4>

            <div class="text-md">
                <b>Tasks</b>
                <ul class="list-disc list-inside mt-1 space-y-1">
                    ${step.tasks.map(t => `<li>${t}</li>`).join("")}
                </ul>
            </div>

            <div class="text-md">
                <b>Project</b>
                <p>${step.project}</p>
            </div>

            <div class="pt-2 border-t">

                <b class="text-md">Resources</b>

                <div class="flex gap-4 mt-2  text-blue-600 text-md">

                    <a href="${step.resources.youtube}" target="_blank">▶ YouTube</a>

                    <a href="${step.resources.course}" target="_blank">🎓 Course</a>

                    <a href="${step.resources.practice}" target="_blank">📊 Practice</a>

                    <a href="${step.resources.github}" target="_blank">💻 GitHub</a>

                    <a href="https://roadmap.sh/" target="_blank">🗺  View Professional Roadmap</a>

                </div>

            </div>

        </div>
        `;
    });
}

        // download report
const downloadBtn = document.getElementById("download-report-btn");

if (downloadBtn) {

    downloadBtn.addEventListener("click", async function () {

        const results = JSON.parse(sessionStorage.getItem("marketResults"));

        if (!results) {
            alert("No analysis available.");
            return;
        }

        const response = await fetch("/generate-report", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ results })
        });

        const blob = await response.blob();

        const link = document.createElement("a");
        link.href = window.URL.createObjectURL(blob);
        link.download = "SkillLens_Report.pdf";
        link.click();
    });




// ================= RESUME RADAR =================

// const radarCanvas = document.getElementById("resumeRadar");

// if (radarCanvas && jobData) {

//     // Combine matching and missing skills, limit to 6
//     const allSkills = [...(jobData.matchingSkills || []), ...(jobData.missingSkills || [])];
//     const radarSkills = allSkills.slice(0, 6);

//     // Only render chart if there are skills to display
//     if (radarSkills.length > 0) {
        
//         const radarValues = radarSkills.map(skill => {
//             return (jobData.matchingSkills || []).includes(skill) ? 100 : 30;
//         });

//         const ctx = radarCanvas.getContext("2d");

//         new Chart(ctx, {
//             type: "radar",
//             data: {
//                 labels: radarSkills,
//                 datasets: [{
//                     label: "Skill Alignment",
//                     data: radarValues,
//                     backgroundColor: "rgba(249,115,22,0.2)",
//                     borderColor: "#f97316",
//                     borderWidth: 2
//                 }]
//             },
//             options: {
//                 responsive: true,
//                 maintainAspectRatio: false,
//                 scales: {
//                     r: {
//                         min: 0,
//                         max: 100,
//                         ticks: {
//                             stepSize: 20
//                         }
//                     }
//                 }
//             }
//         });
//     } else {
//         // Hide canvas if no skills to display
//         radarCanvas.style.display = "none";
//     }

// }

function toggleChat() {
    const body = document.getElementById("chat-body");
    if (body) {
        body.classList.toggle("hidden");
    }
}

 }
 }


});


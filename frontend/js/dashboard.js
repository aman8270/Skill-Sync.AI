let selectedFile = null;

//  FILE SELECT HANDLER (FIXED)
document.addEventListener("DOMContentLoaded", function () {
    const fileInput = document.getElementById("file");
    const fileNameText = document.getElementById("file-name");

    fileInput.addEventListener("change", function () {
        if (this.files && this.files.length > 0) {
            selectedFile = this.files[0];
            fileNameText.innerText = selectedFile.name;
        } else {
            selectedFile = null;
            fileNameText.innerText = "No file selected";
        }
    });
});


//  UPLOAD FUNCTION
async function uploadResume() {
    let btn = document.getElementById("analyzeBtn");

    // CHECK FILE
    if (!selectedFile) {
        alert("Please select a file first!");
        return;
    }

    btn.innerHTML = "Analyzing...";
    btn.disabled = true;

    let formData = new FormData();
    formData.append("file", selectedFile);

    try {
        let token = localStorage.getItem("token");
console.log("TOKEN:", localStorage.getItem("token"));
let res = await fetch("http://127.0.0.1:5000/upload", {
    method: "POST",
    headers: {
        "Authorization": token
    },
    body: formData
});

        let data = await res.json();
        console.log("API RESPONSE:", data);

        if (data.error) {
            alert(data.error + " (Try logging in again)");
            btn.innerHTML = "Analyze Again";
            btn.disabled = false;
            return;
        }

        // 🔥 KEEP FILE NAME (MAIN FIX)
        setTimeout(() => {
            document.getElementById("file-name").innerText = selectedFile.name;
        }, 100);

        // SHOW RESULT
        document.getElementById("result").classList.remove("hidden");

        // SCORE
        document.getElementById("score").innerText = data.score;

        // PROGRESS BAR
        document.getElementById("progress-bar").style.width = data.score + "%";

        // SKILLS
        document.getElementById("skills").innerHTML =
            data.skills.map(skill => `<span class="skill-tag">${skill}</span>`).join("");

        // JOBS
        document.getElementById("jobs").innerHTML =
            data.recommended_jobs.map(job => `
                <div class="job-card">
                    <h3>${job.title}</h3>

                    <p>Match: ${job.score}% (${job.match_level})</p>

                    <p>Skills: ${(job.skills_matched || []).join(", ")}</p>

                    <p>Missing: ${(job.missing_skills || []).join(", ")}</p>

                    <p>${job.reason}</p>

                    <a href="https://www.linkedin.com/jobs/search/?keywords=${job.title}" target="_blank">
                        Apply Now
                    </a>
                </div>
            `).join("");
            document.getElementById("feedback").innerHTML =
                data.feedback.map(f => `<li>${f}</li>`).join("");

    } catch (error) {
        alert("Error connecting to backend");
        console.log(error);
    }

    btn.innerHTML = "Analyze Again";
    btn.disabled = false;
}
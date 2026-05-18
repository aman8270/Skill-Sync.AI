async function uploadResume() {
    let fileInput = document.getElementById("resume");
    let file = fileInput.files[0];

    let formData = new FormData();
    formData.append("file", file);

    let response = await fetch("http://127.0.0.1:5000/upload", {
        method: "POST",
        body: formData
    });

    let data = await response.json();
    console.log(data);  // DEBUG

    document.getElementById("result").classList.remove("hidden");

    // ✅ Safe Score
    let score = data.score || 0;
    document.getElementById("score").innerText = score;
    document.getElementById("progress-bar").style.width = score + "%";

    // ✅ Safe Skills
    let skillsList = document.getElementById("skills");
    skillsList.innerHTML = "";
    (data.skills || []).forEach(skill => {
        let li = document.createElement("li");
        li.innerText = skill;
        skillsList.appendChild(li);
    });

    // ✅ Safe Roles
    document.getElementById("roles").innerText =
        (data.experience_roles || []).join(", ") || "Not detected";

    // ✅ Safe Jobs
    let jobsDiv = document.getElementById("jobs");
    jobsDiv.innerHTML = "";

    (data.recommended_jobs || []).forEach(job => {
        let div = document.createElement("div");
        div.className = "job-card";

        if (typeof job === "object") {
            div.innerHTML = `<b>${job.title}</b><br>Score: ${job.score}`;
        } else {
            div.innerHTML = `<b>${job}</b>`;
        }

        jobsDiv.appendChild(div);
    });
}
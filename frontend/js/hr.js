async function uploadHR() {

    let jobDesc = document.getElementById("jobDesc").value;
    let files = document.getElementById("resumes").files;
    let jobFile = document.getElementById("jobFile") ? document.getElementById("jobFile").files[0] : null;

    if ((!jobDesc && !jobFile) || files.length === 0) {
        alert("Provide job description (text or file) and at least one resume");
        return;
    }

    if (files.length > 10) {
        alert("Maximum of 10 resumes allowed");
        return;
    }

    let formData = new FormData();
    formData.append("job_description", jobDesc);

    // Use the already declared jobFile
    if (jobFile) {
        formData.append("job_file", jobFile);
    }

    for (let i = 0; i < files.length; i++) {
        formData.append("resumes", files[i]);
    }

    let token = localStorage.getItem("token");
    console.log("TOKEN:", token);
    
    let res = await fetch("http://127.0.0.1:5000/hr-upload", {
        method: "POST",
        headers: {
            "Authorization": token
        },
        body: formData
    });

    let data = await res.json();
    
    if (data.error) {
        alert("Backend Error: " + data.error);
        return;
    }

    let resultsDiv = document.getElementById("results");
    
    let jobDomainHtml = data.job_role ? `<h3 style="color:#38bdf8; text-align:center; margin-bottom: 5px;">DETECTED JOB ROLE: ${data.job_role}</h3>` : "";
    resultsDiv.innerHTML = `${jobDomainHtml}<h2 style="text-align:center; margin-bottom:20px;">Top Candidates</h2>`;

    data.candidates.forEach((c, index) => {
        let skillsHtml = "";
        if (c.skills && c.skills.length > 0) {
            skillsHtml = c.skills.map(skill => `<span class="skill-tag">${skill.toUpperCase()}</span>`).join("");
        } else {
            skillsHtml = `<span class="skill-tag" style="background: #450a0a; color: #fca5a5; border-color: #7f1d1d;">No technical match detected</span>`;
        }

        resultsDiv.innerHTML += `
            <div class="candidate ${index === 0 ? 'top' : ''}">
                <h3>#${index + 1} - ${c.name}</h3>
                <p>Score: ${c.score}%</p>
                <div class="progress">
                    <div class="progress-bar" style="width:${c.score}%"></div>
                </div>
                <p style="margin-top: 15px;"><b>Skills:</b> <br><br> ${skillsHtml}</p>
                ${index === 0 ? "<p style='color:#38bdf8; margin-top: 15px; font-weight: bold;'>Top Match</p>" : ""}
            </div>
        `;
    });
}
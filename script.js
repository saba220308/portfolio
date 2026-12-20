
// MOBILE NAVIGATION

const menuToggle = document.getElementById("menu-toggle");
const navLinks = document.getElementById("nav-links");

menuToggle.addEventListener("click", () => {

    const isOpen = navLinks.classList.toggle("show");

    menuToggle.setAttribute("aria-expanded", isOpen);

    menuToggle.innerHTML = isOpen
        ? '<i class="fas fa-times"></i>'
        : '<i class="fas fa-bars"></i>';

});


// CLOSE MENU AFTER CLICKING A LINK

document.querySelectorAll(".nav-links a").forEach(link => {

    link.addEventListener("click", () => {

        navLinks.classList.remove("show");

        menuToggle.setAttribute("aria-expanded", "false");

        menuToggle.innerHTML = '<i class="fas fa-bars"></i>';

    });

});


// TYPING ANIMATION

const typingText = document.getElementById("typing-text");

const words = [
    "Web Developer",
    "Python Programmer",
    "AI & DS Student",
    "Problem Solver"
];

let wordIndex = 0;
let charIndex = 0;
let deleting = false;

function typeEffect() {

    const currentWord = words[wordIndex];

    if (deleting) {

        charIndex--;

    } else {

        charIndex++;

    }

    typingText.textContent = currentWord.substring(0, charIndex);

    let speed = deleting ? 60 : 100;

    if (!deleting && charIndex === currentWord.length) {

        deleting = true;
        speed = 1200;

    } else if (deleting && charIndex === 0) {

        deleting = false;

        wordIndex = (wordIndex + 1) % words.length;

        speed = 400;

    }

    setTimeout(typeEffect, speed);

}

typeEffect();


// CONTACT FORM - FLASK API INTEGRATION

const contactForm = document.getElementById("contact-form");

contactForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const status = document.getElementById("form-status");

    const contactData = {
        name: document.getElementById("contact-name").value.trim(),
        email: document.getElementById("contact-email").value.trim(),
        subject: document.getElementById("contact-subject").value.trim(),
        message: document.getElementById("contact-message").value.trim()
    };

    const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

    if (!contactData.name ||
        !contactData.email ||
        !contactData.subject ||
        !contactData.message) {

        status.textContent = "Please fill in all fields.";
        return;
    }

    if (!emailPattern.test(contactData.email)) {

        status.textContent = "Enter a valid email address.";
        return;
    }

    status.textContent = "Sending message...";

    try {

        const response = await fetch(
            "http://127.0.0.1:5000/api/contact",
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify(contactData)
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.message || "Unable to send message.");
        }

        status.textContent = result.message;

        contactForm.reset();

    } catch (error) {

        console.error("Contact API error:", error);

        status.textContent =
            "Unable to connect to the server. Please try again.";

    }

});


// ACTIVE NAVIGATION

const sections = document.querySelectorAll("section[id]");
const navItems = document.querySelectorAll(".nav-links a");

window.addEventListener("scroll", () => {

    let currentSection = "";

    sections.forEach(section => {

        const sectionTop = section.offsetTop - 120;

        if (window.scrollY >= sectionTop) {

            currentSection = section.getAttribute("id");

        }

    });

    navItems.forEach(link => {

        link.classList.remove("active");

        if (link.getAttribute("href") === "#" + currentSection) {

            link.classList.add("active");

        }

    });

});


// LOAD PROJECTS FROM MYSQL THROUGH FLASK API

async function loadProjects() {

    const projectsGrid = document.getElementById("projects-grid");

    try {

        const response = await fetch(
            "http://127.0.0.1:5000/api/projects"
        );

        if (!response.ok) {
            throw new Error("Unable to load projects");
        }

        const result = await response.json();

        projectsGrid.innerHTML = "";

        if (result.projects.length === 0) {
            projectsGrid.innerHTML = "<p>No projects available.</p>";
            return;
        }

        result.projects.forEach(project => {

            const techTags = project.technologies
                .map(tech => `<span>${escapeHTML(tech)}</span>`)
                .join("");

            const card = document.createElement("div");

            card.className = "project-card";

            card.innerHTML = `
                <div class="project-icon">
                    <i class="fas fa-code"></i>
                </div>

                <div class="project-info">

                    <span class="project-category">
                        ${escapeHTML(project.category || "Development")}
                    </span>

                    <h3>${escapeHTML(project.name)}</h3>

                    <p>${escapeHTML(project.description || "")}</p>

                    <div class="tech-tags">
                        ${techTags}
                    </div>

                    <a href="${safeGitHubURL(project.github)}"
                       target="_blank"
                       rel="noopener noreferrer"
                       class="project-link">
                        GitHub <i class="fas fa-arrow-right"></i>
                    </a>

                </div>
            `;

            projectsGrid.appendChild(card);

        });

    } catch (error) {

        console.error("Project loading error:", error);

        projectsGrid.innerHTML =
            "<p>Unable to load projects. Please try again later.</p>";

    }

}


// BASIC HTML OUTPUT ESCAPING

function escapeHTML(value) {

    return String(value).replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[character]);

}


// ONLY ALLOW TRUSTED GITHUB LINKS

function safeGitHubURL(value) {

    try {

        const url = new URL(value);

        if (url.protocol === "https:" &&
            url.hostname === "github.com") {
            return url.href;
        }

    } catch (error) {
        // Invalid URL
    }

    return "https://github.com/saba220308";

}


// RUN WHEN PAGE LOADS

loadProjects();

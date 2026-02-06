/**
 * User and Screening JavaScript Module
 * Handles user authentication state and resume screening functionality
 */

// API Base URLs
const API_URL = 'http://127.0.0.1:8000/api/auth/';
const SCREENING_URL = 'http://127.0.0.1:8000/api/screening/';

// ==================== AUTHENTICATION ====================

/**
 * Get the authentication token from storage
 */
function getToken() {
    return localStorage.getItem('token') || sessionStorage.getItem('token');
}

/**
 * Get the current user from storage
 */
function getCurrentUser() {
    const user = localStorage.getItem('user') || sessionStorage.getItem('user');
    return user ? JSON.parse(user) : null;
}

/**
 * Check if user is authenticated
 */
function isAuthenticated() {
    return !!getToken();
}

/**
 * Logout user
 */
function logout() {
    const token = getToken();
    
    if (token) {
        fetch(`${API_URL}logout/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({ 
                refresh_token: localStorage.getItem('refresh_token') || sessionStorage.getItem('refresh_token') 
            })
        }).catch(console.error);
    }
    
    localStorage.removeItem('user');
    localStorage.removeItem('token');
    localStorage.removeItem('refresh_token');
    sessionStorage.removeItem('user');
    sessionStorage.removeItem('token');
    sessionStorage.removeItem('refresh_token');
    
    window.location.href = 'login.html';
}

/**
 * Update user UI based on authentication state
 */
function updateAuthUI() {
    const user = getCurrentUser();
    const userInfo = document.getElementById('userInfo');
    const loginPrompt = document.getElementById('loginPrompt');
    
    if (user && userInfo) {
        userInfo.style.display = 'flex';
        document.getElementById('userName').textContent = user.full_name || user.email.split('@')[0];
        document.getElementById('userEmail').textContent = user.email;
        if (loginPrompt) loginPrompt.style.display = 'none';
    } else if (userInfo) {
        userInfo.style.display = 'none';
        if (loginPrompt) loginPrompt.style.display = 'block';
    }
}

// ==================== RESUME SCREENING ====================

let selectedFile = null;

/**
 * Initialize the resume screening functionality
 */
function initScreening() {
    const dropArea = document.getElementById('dropArea');
    const fileInput = document.getElementById('fileInput');
    const analyzeBtn = document.getElementById('analyzeBtn');
    const jobDescription = document.getElementById('jobDescription');
    const charCount = document.getElementById('charCount');

    if (!dropArea || !fileInput) return;

    // Drag and drop events
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropArea.addEventListener(eventName, preventDefaults, false);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    ['dragenter', 'dragover'].forEach(eventName => {
        dropArea.addEventListener(eventName, () => {
            dropArea.style.borderColor = '#667eea';
            dropArea.style.background = '#f0f4ff';
        });
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropArea.addEventListener(eventName, () => {
            dropArea.style.borderColor = '#3498db';
            dropArea.style.background = 'transparent';
        });
    });

    dropArea.addEventListener('drop', handleDrop);
    fileInput.addEventListener('change', handleFileSelect);

    // Job description character count
    if (jobDescription && charCount) {
        jobDescription.addEventListener('input', () => {
            charCount.textContent = jobDescription.value.length;
            checkAnalyzeReady();
        });
    }

    // Analyze button
    if (analyzeBtn) {
        analyzeBtn.addEventListener('click', analyzeResume);
    }

    updateAuthUI();
}

/**
 * Handle file drop
 */
function handleDrop(e) {
    const dt = e.dataTransfer;
    const files = dt.files;
    handleFiles(files);
}

/**
 * Handle file selection
 */
function handleFileSelect(e) {
    const files = e.target.files;
    handleFiles(files);
}

/**
 * Process uploaded files
 */
function handleFiles(files) {
    if (files.length > 0) {
        const file = files[0];
        
        // Validate file type
        const allowedTypes = ['.pdf', '.doc', '.docx', '.txt'];
        const fileExt = '.' + file.name.split('.').pop().toLowerCase();
        
        if (!allowedTypes.includes(fileExt)) {
            alert('Invalid file type! Please upload PDF, DOCX, or TXT files.');
            return;
        }
        
        // Validate file size (5MB max)
        if (file.size > 5 * 1024 * 1024) {
            alert('File too large! Maximum size is 5MB.');
            return;
        }
        
        selectedFile = file;
        
        // Update UI
        const fileInfo = document.getElementById('fileInfo');
        const fileName = document.getElementById('fileName');
        const dropArea = document.getElementById('dropArea');
        
        if (fileInfo) {
            fileInfo.style.display = 'flex';
            fileName.textContent = file.name;
        }
        
        if (dropArea) {
            dropArea.style.display = 'none';
        }
        
        checkAnalyzeReady();
    }
}

/**
 * Remove selected file
 */
function removeFile() {
    selectedFile = null;
    
    const fileInfo = document.getElementById('fileInfo');
    const dropArea = document.getElementById('dropArea');
    const fileInput = document.getElementById('fileInput');
    
    if (fileInfo) fileInfo.style.display = 'none';
    if (dropArea) dropArea.style.display = 'block';
    if (fileInput) fileInput.value = '';
    
    checkAnalyzeReady();
}

/**
 * Check if analysis can proceed
 */
function checkAnalyzeReady() {
    const analyzeBtn = document.getElementById('analyzeBtn');
    const jobDescription = document.getElementById('jobDescription');
    
    if (analyzeBtn) {
        analyzeBtn.disabled = !(selectedFile && jobDescription && jobDescription.value.trim().length > 0);
    }
}

/**
 * Analyze resume against job description
 */
async function analyzeResume() {
    if (!selectedFile) {
        alert('Please select a resume file first.');
        return;
    }
    
    const jobDescription = document.getElementById('jobDescription').value.trim();
    if (!jobDescription) {
        alert('Please enter a job description.');
        return;
    }
    
    const token = getToken();
    if (!token) {
        alert('Please login to analyze resumes.');
        window.location.href = 'login.html';
        return;
    }
    
    const analyzeBtn = document.getElementById('analyzeBtn');
    const loading = document.getElementById('loading');
    const resultArea = document.getElementById('resultArea');
    
    // Show loading
    if (analyzeBtn) analyzeBtn.disabled = true;
    if (loading) loading.style.display = 'block';
    if (resultArea) resultArea.style.display = 'none';
    
    try {
        const formData = new FormData();
        formData.append('resume', selectedFile);
        formData.append('job_description', jobDescription);
        
        const response = await fetch(`${SCREENING_URL}analyze/`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`
            },
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok) {
            displayResults(data);
        } else {
            const message = data.error || data.detail || 'Analysis failed. Please try again.';
            alert(message);
        }
    } catch (error) {
        console.error('Analysis Error:', error);
        alert('Cannot connect to server. Make sure Django backend is running!');
    } finally {
        if (analyzeBtn) analyzeBtn.disabled = false;
        if (loading) loading.style.display = 'none';
    }
}

/**
 * Display analysis results
 */
function displayResults(data) {
    const resultArea = document.getElementById('resultArea');
    const matchScore = document.getElementById('matchScore');
    const skillsPercent = document.getElementById('skillsPercent');
    const expPercent = document.getElementById('expPercent');
    const skillsProgress = document.getElementById('skillsProgress');
    const expProgress = document.getElementById('expProgress');
    
    // Score styling
    const scoreClass = data.match_score >= 70 ? 'score-high' : 
                      data.match_score >= 40 ? 'score-medium' : 'score-low';
    
    if (matchScore) {
        matchScore.textContent = `${data.match_score}%`;
        matchScore.className = `score ${scoreClass}`;
    }
    
    if (skillsPercent) skillsPercent.textContent = `${data.skills_match_score}%`;
    if (skillsProgress) skillsProgress.style.width = `${data.skills_match_score}%`;
    if (expPercent) expPercent.textContent = `${data.experience_match_score}%`;
    if (expProgress) expProgress.style.width = `${data.experience_match_score}%`;
    
    // Extracted info
    const extractedInfo = data.extracted_info || {};
    document.getElementById('candidateEmail').textContent = extractedInfo.email || '-';
    document.getElementById('candidatePhone').textContent = extractedInfo.phone || '-';
    document.getElementById('candidateExperience').textContent = 
        extractedInfo.experience_years ? `${extractedInfo.experience_years} years` : '-';
    
    // Skills tags
    const skillsContainer = document.getElementById('candidateSkills');
    if (skillsContainer && extractedInfo.skills) {
        skillsContainer.innerHTML = extractedInfo.skills.map(skill => 
            `<span class="tag">${skill}</span>`
        ).join('');
    } else if (skillsContainer) {
        skillsContainer.innerHTML = '<span style="color: #999;">No skills detected</span>';
    }
    
    // Education tags
    const educationContainer = document.getElementById('candidateEducation');
    if (educationContainer && extractedInfo.education && extractedInfo.education.length > 0) {
        educationContainer.innerHTML = extractedInfo.education.map(edu => 
            `<span class="tag">${edu}</span>`
        ).join('');
    } else if (educationContainer) {
        educationContainer.innerHTML = '<span style="color: #999;">No education detected</span>';
    }
    
    // Matched/Missing skills
    const matchedSkills = document.getElementById('matchedSkills');
    const missingSkills = document.getElementById('missingSkills');
    
    if (matchedSkills) {
        matchedSkills.textContent = data.matched_skills && data.matched_skills.length > 0 
            ? data.matched_skills.join(', ') 
            : 'None detected';
    }
    if (missingSkills) {
        missingSkills.textContent = data.missing_skills && data.missing_skills.length > 0 
            ? data.missing_skills.join(', ') 
            : 'None';
    }
    
    // Analysis notes
    const analysisText = document.getElementById('analysisText');
    if (analysisText) {
        analysisText.textContent = data.analysis_notes || 'No additional notes available.';
    }
    
    // Show results
    if (resultArea) resultArea.style.display = 'block';
    
    // Scroll to results
    resultArea?.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', initScreening);

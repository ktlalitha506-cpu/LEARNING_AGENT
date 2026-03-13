/**
 * Timer.js - Countdown timer for tasks
 * Manages 5-minute task timer with warning indicators
 */

class TaskTimer {
    constructor(elementId = 'timer-display', durationSeconds = 300) {
        this.element = document.getElementById(elementId);
        this.duration = durationSeconds;
        this.remaining = durationSeconds;
        this.isRunning = false;
        this.intervalId = null;
    }

    start() {
        if (this.isRunning) return;
        
        this.isRunning = true;
        this.intervalId = setInterval(() => this.tick(), 1000);
    }

    pause() {
        this.isRunning = false;
        if (this.intervalId) {
            clearInterval(this.intervalId);
            this.intervalId = null;
        }
    }

    resume() {
        if (!this.isRunning && this.remaining > 0) {
            this.start();
        }
    }

    reset() {
        this.pause();
        this.remaining = this.duration;
        this.update();
    }

    tick() {
        if (this.remaining > 0) {
            this.remaining--;
            this.update();
        } else {
            this.pause();
            this.onTimeUp();
        }
    }

    update() {
        if (this.element) {
            const minutes = Math.floor(this.remaining / 60);
            const seconds = this.remaining % 60;
            const timeStr = `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
            
            this.element.textContent = `⏱️ ${timeStr}`;
            
            // Add warning class if time is running out
            if (this.remaining < 60) {
                this.element.classList.add('warning');
            } else {
                this.element.classList.remove('warning');
            }
            
            // Trigger warning callback
            if (this.remaining === 60) {
                this.onOneMinuteRemaining();
            }
        }
    }

    getRemaining() {
        return this.remaining;
    }

    isTimeUp() {
        return this.remaining <= 0;
    }

    onTimeUp() {
        // Override this method to handle time up event
        console.log('Time is up!');
        if (this.element) {
            this.element.textContent = '⏱️ Time Up!';
        }
    }

    onOneMinuteRemaining() {
        // Override this method for warning at 60 seconds
        console.log('One minute remaining');
    }
}

/**
 * Initialize timers when document is ready
 */
document.addEventListener('DOMContentLoaded', function() {
    // Auto-initialize timer if timer element exists
    const timerElement = document.getElementById('timer-display');
    if (timerElement && !window.taskTimer) {
        window.taskTimer = new TaskTimer('timer-display', 300);
        window.taskTimer.start();
    }
});

/**
 * Helper functions for quiz validation
 */

function validateQuizAnswer(userAnswer, correctAnswer) {
    return userAnswer.toLowerCase().trim() === correctAnswer.toLowerCase().trim();
}

function calculateScore(correctAnswers, totalQuestions) {
    return Math.round((correctAnswers / totalQuestions) * 100);
}

function isPassing(score, passingScore = 60) {
    return score >= passingScore;
}

/**
 * Task submission helper
 */
async function submitTaskHelper(moduleId, taskContent) {
    if (!taskContent || taskContent.trim().length === 0) {
        alert('Please provide your answer before submitting');
        return false;
    }

    try {
        const response = await fetch(`/submit-task/${moduleId}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                content: taskContent
            })
        });

        const data = await response.json();
        return data.success;
    } catch (error) {
        console.error('Error submitting task:', error);
        return false;
    }
}

/**
 * Quiz submission helper
 */
async function submitQuizHelper(moduleId, userAnswer) {
    if (!userAnswer || userAnswer.trim().length === 0) {
        alert('Please provide your answer before submitting');
        return null;
    }

    try {
        const formData = new FormData();
        formData.append('answer', userAnswer);

        const response = await fetch(`/submit-quiz/${moduleId}`, {
            method: 'POST',
            body: formData
        });

        const data = await response.json();
        return data;
    } catch (error) {
        console.error('Error submitting quiz:', error);
        return null;
    }
}

/**
 * Disable elements after submission
 */
function disableElement(elementId) {
    const element = document.getElementById(elementId);
    if (element) {
        element.disabled = true;
        element.classList.add('disabled');
    }
}

function enableElement(elementId) {
    const element = document.getElementById(elementId);
    if (element) {
        element.disabled = false;
        element.classList.remove('disabled');
    }
}

/**
 * Show/hide loading spinner
 */
function showLoading(containerId) {
    const container = document.getElementById(containerId);
    if (container) {
        container.innerHTML = '<div class="spinner"></div><p>Loading...</p>';
    }
}

function hideLoading(containerId) {
    const container = document.getElementById(containerId);
    if (container) {
        container.innerHTML = '';
    }
}

/**
 * Show alert message
 */
function showAlert(message, type = 'info', containerId = null) {
    const alertClass = `alert alert-${type}`;
    const alertHTML = `
        <div class="${alertClass}">
            ${message}
            <button class="alert-close" onclick="this.parentElement.style.display='none';">&times;</button>
        </div>
    `;

    if (containerId) {
        document.getElementById(containerId).innerHTML = alertHTML;
    } else {
        document.body.insertAdjacentHTML('afterbegin', alertHTML);
    }

    // Auto-hide after 5 seconds
    setTimeout(() => {
        const alerts = document.querySelectorAll(`.alert-${type}`);
        alerts.forEach(alert => {
            if (alert.parentElement) {
                alert.remove();
            }
        });
    }, 5000);
}

/**
 * Store quiz answer in session storage
 */
function saveAnswer(questionId, answer) {
    const answers = JSON.parse(sessionStorage.getItem('quiz_answers') || '{}');
    answers[questionId] = answer;
    sessionStorage.setItem('quiz_answers', JSON.stringify(answers));
}

function getAnswer(questionId) {
    const answers = JSON.parse(sessionStorage.getItem('quiz_answers') || '{}');
    return answers[questionId] || '';
}

function clearAnswers() {
    sessionStorage.removeItem('quiz_answers');
}

/**
 * Format time for display
 */
function formatTime(seconds) {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;

    if (hours > 0) {
        return `${hours}:${String(minutes).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
    } else {
        return `${minutes}:${String(secs).padStart(2, '0')}`;
    }
}

/**
 * Progress tracker
 */
class ProgressTracker {
    constructor(courseId, userId) {
        this.courseId = courseId;
        this.userId = userId;
    }

    async getProgress() {
        try {
            const response = await fetch(`/api/progress/${this.courseId}`);
            const data = await response.json();
            return data;
        } catch (error) {
            console.error('Error fetching progress:', error);
            return null;
        }
    }

    async getModuleStatus(moduleId) {
        try {
            const response = await fetch(`/api/module-status/${moduleId}`);
            const data = await response.json();
            return data;
        } catch (error) {
            console.error('Error fetching module status:', error);
            return null;
        }
    }
}

// Export for use in modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        TaskTimer,
        validateQuizAnswer,
        calculateScore,
        isPassing
    };
}

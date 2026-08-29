// ============================================================
// RansomGuard AI - Dashboard JavaScript
// ============================================================


// ============================================================
// GET HTML ELEMENTS
// ============================================================

const riskScore = document.getElementById("riskScore");
const riskLevel = document.getElementById("riskLevel");
const suspiciousCount = document.getElementById("suspiciousCount");
const alertCount = document.getElementById("alertCount");

const reasons = document.getElementById("reasons");
const suspiciousFiles = document.getElementById("suspiciousFiles");

const eventsTable = document.getElementById("eventsTable");
const alertsTable = document.getElementById("alertsTable");

const alarmBox = document.getElementById("alarmBox");
const alarm = document.getElementById("ransomwareAlarm");
const stopAlarmButton = document.getElementById("stopAlarmButton");


// ============================================================
// ALARM VARIABLES
// ============================================================

let alarmPlaying = false;

// IMPORTANT:
// When true, the alarm cannot restart.
let alarmStopped = false;

// Previous suspicious file count
let previousSuspiciousCount = 0;


// ============================================================
// STOP BUTTON
// ============================================================
//
// We use addEventListener instead of onclick.
// This guarantees the button is connected to stopAlarm().
// ============================================================

if (stopAlarmButton) {

    stopAlarmButton.addEventListener(
        "click",
        function () {

            console.log(
                "🛑 STOP ALARM BUTTON CLICKED"
            );

            stopAlarm();

        }
    );

}


// ============================================================
// START ALARM
// ============================================================

function startAlarm() {

    console.log(
        "🔊 startAlarm() called"
    );


    // --------------------------------------------------------
    // If user has already stopped the alarm, DO NOT restart.
    // --------------------------------------------------------

    if (alarmStopped) {

        console.log(
            "🔇 Alarm is locked by STOP button."
        );

        return;

    }


    // --------------------------------------------------------
    // Make alarm box visible
    // --------------------------------------------------------

    if (alarmBox) {

        alarmBox.classList.remove(
            "hidden"
        );

    }


    // --------------------------------------------------------
    // If already playing, don't start again.
    // --------------------------------------------------------

    if (alarmPlaying) {

        return;

    }


    // --------------------------------------------------------
    // Check audio element
    // --------------------------------------------------------

    if (!alarm) {

        console.error(
            "❌ ransomwareAlarm audio element not found."
        );

        return;

    }


    // --------------------------------------------------------
    // Start WAV sound
    // --------------------------------------------------------

    alarm.currentTime = 0;

    alarm.volume = 1;


    const playPromise =
        alarm.play();


    if (playPromise !== undefined) {

        playPromise
            .then(
                function () {

                    alarmPlaying =
                        true;


                    console.log(
                        "🔊 ALARM SOUND PLAYING"
                    );

                }
            )
            .catch(
                function (error) {

                    console.error(
                        "❌ Alarm could not play:",
                        error
                    );

                }
            );

    }

}


// ============================================================
// STOP ALARM
// ============================================================

function stopAlarm() {

    console.log(
        "🛑 stopAlarm() START"
    );


    // ========================================================
    // VERY IMPORTANT
    // ========================================================
    //
    // Lock the alarm BEFORE stopping it.
    //
    // The dashboard refreshes every second.
    // This prevents that refresh from immediately
    // starting the alarm again.
    // ========================================================

    alarmStopped = true;


    // ========================================================
    // STOP AUDIO
    // ========================================================

    if (alarm) {

        try {

            alarm.pause();

            alarm.currentTime = 0;

            alarm.volume = 0;

            console.log(
                "🔇 WAV AUDIO STOPPED"
            );

        }

        catch (error) {

            console.error(
                "Error stopping audio:",
                error
            );

        }

    }


    // ========================================================
    // UPDATE STATE
    // ========================================================

    alarmPlaying = false;


    // ========================================================
    // HIDE ALARM BOX
    // ========================================================

    if (alarmBox) {

        alarmBox.classList.add(
            "hidden"
        );

    }


    console.log(
        "✅ ALARM COMPLETELY STOPPED"
    );

}


// ============================================================
// RESET ALARM
// ============================================================
//
// This happens ONLY when there are no suspicious files.
// Then a future NEW suspicious file can trigger the alarm.
// ============================================================

function resetAlarm() {

    console.log(
        "🔄 Alarm reset."
    );


    alarmStopped = false;


    if (alarm) {

        alarm.volume = 1;

    }

}


// ============================================================
// UPDATE STATUS
// ============================================================

async function updateStatus() {

    try {

        const response =
            await fetch(
                "/api/status"
            );


        if (!response.ok) {

            throw new Error(
                "Status API error"
            );

        }


        const data =
            await response.json();


        console.log(
            "Risk status:",
            data
        );


        // ----------------------------------------------------
        // RISK SCORE
        // ----------------------------------------------------

        if (riskScore) {

            riskScore.textContent =
                data.score;

        }


        // ----------------------------------------------------
        // RISK LEVEL
        // ----------------------------------------------------

        if (riskLevel) {

            riskLevel.textContent =
                data.level;


            riskLevel.classList.remove(
                "safe",
                "suspicious",
                "high-risk"
            );


            if (
                data.level === "SAFE"
            ) {

                riskLevel.classList.add(
                    "safe"
                );

            }

            else if (
                data.level === "SUSPICIOUS"
            ) {

                riskLevel.classList.add(
                    "suspicious"
                );

            }

            else if (
                data.level === "HIGH RISK"
            ) {

                riskLevel.classList.add(
                    "high-risk"
                );

            }

        }


        // ----------------------------------------------------
        // DETECTION REASONS
        // ----------------------------------------------------

        if (reasons) {

            reasons.innerHTML = "";


            if (
                data.reasons &&
                data.reasons.length > 0
            ) {

                data.reasons.forEach(
                    function (reason) {

                        const li =
                            document.createElement(
                                "li"
                            );


                        li.textContent =
                            reason;


                        reasons.appendChild(
                            li
                        );

                    }
                );

            }

            else {

                const li =
                    document.createElement(
                        "li"
                    );


                li.textContent =
                    "No suspicious behaviour detected.";


                reasons.appendChild(
                    li
                );

            }

        }


        // ----------------------------------------------------
        // DO NOT START ALARM HERE
        // ----------------------------------------------------
        //
        // Alarm is controlled ONLY by suspicious-file
        // detection below.
        //
        // This is important because otherwise /api/status
        // can restart the alarm after STOP is pressed.
        // ----------------------------------------------------

    }

    catch (error) {

        console.error(
            "Status error:",
            error
        );

    }

}


// ============================================================
// UPDATE SUSPICIOUS FILES
// ============================================================

async function updateSuspiciousFiles() {

    try {

        const response =
            await fetch(
                "/api/suspicious-files"
            );


        if (!response.ok) {

            throw new Error(
                "Suspicious files API error"
            );

        }


        const files =
            await response.json();


        const currentCount =
            files.length;


        // ----------------------------------------------------
        // UPDATE COUNT
        // ----------------------------------------------------

        if (suspiciousCount) {

            suspiciousCount.textContent =
                currentCount;

        }


        // ====================================================
        // NO SUSPICIOUS FILES
        // ====================================================

        if (currentCount === 0) {

            // Hide alarm
            if (alarmBox) {

                alarmBox.classList.add(
                    "hidden"
                );

            }


            // Stop sound if necessary
            if (alarmPlaying) {

                if (alarm) {

                    alarm.pause();

                    alarm.currentTime = 0;

                }

                alarmPlaying = false;

            }


            // Allow a future detection
            alarmStopped = false;


            previousSuspiciousCount = 0;

        }


        // ====================================================
        // NEW SUSPICIOUS FILE
        // ====================================================

        else if (
            currentCount >
            previousSuspiciousCount
        ) {

            console.log(
                "🚨 NEW SUSPICIOUS FILE DETECTED!"
            );


            // New detection starts a new alarm
            alarmStopped = false;


            startAlarm();


            previousSuspiciousCount =
                currentCount;

        }


        // ====================================================
        // EXISTING SUSPICIOUS FILE
        // ====================================================

        else {

            /*
             IMPORTANT:

             We do NOT call startAlarm() here.

             Therefore:

             Suspicious file
                    ↓
                 Alarm
                    ↓
                 STOP
                    ↓
             Alarm stays stopped
            */

            previousSuspiciousCount =
                currentCount;

        }


        // ====================================================
        // DISPLAY SUSPICIOUS FILES
        // ====================================================

        if (suspiciousFiles) {

            suspiciousFiles.innerHTML =
                "";


            if (files.length === 0) {

                suspiciousFiles.innerHTML =
                    "<p>No suspicious files detected.</p>";

            }

            else {

                files.forEach(
                    function (file) {

                        const div =
                            document.createElement(
                                "div"
                            );


                        div.className =
                            "suspicious-file";


                        const title =
                            document.createElement(
                                "strong"
                            );


                        title.textContent =
                            "🚨 Suspicious File";


                        const path =
                            document.createElement(
                                "p"
                            );


                        path.textContent =
                            "File: " +
                            file.path;


                        const time =
                            document.createElement(
                                "p"
                            );


                        time.textContent =
                            "Time: " +
                            file.time;


                        div.appendChild(
                            title
                        );


                        div.appendChild(
                            path
                        );


                        div.appendChild(
                            time
                        );


                        suspiciousFiles.appendChild(
                            div
                        );

                    }
                );

            }

        }

    }

    catch (error) {

        console.error(
            "Suspicious files error:",
            error
        );

    }

}


// ============================================================
// UPDATE EVENTS
// ============================================================

async function updateEvents() {

    try {

        const response =
            await fetch(
                "/api/events"
            );


        if (!response.ok) {

            throw new Error(
                "Events API error"
            );

        }


        const events =
            await response.json();


        if (!eventsTable) {

            return;

        }


        eventsTable.innerHTML =
            "";


        if (events.length === 0) {

            eventsTable.innerHTML = `
                <tr>
                    <td colspan="4">
                        No events detected.
                    </td>
                </tr>
            `;

            return;

        }


        events.forEach(
            function (event) {

                const row =
                    document.createElement(
                        "tr"
                    );


                const time =
                    document.createElement(
                        "td"
                    );


                time.textContent =
                    event.time;


                const type =
                    document.createElement(
                        "td"
                    );


                type.textContent =
                    event.type;


                const path =
                    document.createElement(
                        "td"
                    );


                path.textContent =
                    event.path;


                const status =
                    document.createElement(
                        "td"
                    );


                if (event.suspicious) {

                    status.textContent =
                        "🚨 Suspicious";


                    status.className =
                        "high-risk";

                }

                else {

                    status.textContent =
                        "Normal";


                    status.className =
                        "safe";

                }


                row.appendChild(time);

                row.appendChild(type);

                row.appendChild(path);

                row.appendChild(status);


                eventsTable.appendChild(row);

            }
        );

    }

    catch (error) {

        console.error(
            "Events error:",
            error
        );

    }

}


// ============================================================
// UPDATE SECURITY ALERTS
// ============================================================

async function updateAlerts() {

    try {

        const response =
            await fetch(
                "/api/alerts"
            );


        if (!response.ok) {

            throw new Error(
                "Alerts API error"
            );

        }


        const alerts =
            await response.json();


        // ----------------------------------------------------
        // ALERT COUNT
        // ----------------------------------------------------

        if (alertCount) {

            alertCount.textContent =
                alerts.length;

        }


        if (!alertsTable) {

            return;

        }


        alertsTable.innerHTML =
            "";


        if (alerts.length === 0) {

            alertsTable.innerHTML = `
                <tr>
                    <td colspan="4">
                        No alerts.
                    </td>
                </tr>
            `;

            return;

        }


        alerts.forEach(
            function (alertData) {

                const row =
                    document.createElement(
                        "tr"
                    );


                const time =
                    document.createElement(
                        "td"
                    );


                time.textContent =
                    alertData.time;


                const score =
                    document.createElement(
                        "td"
                    );


                score.textContent =
                    alertData.score;


                const level =
                    document.createElement(
                        "td"
                    );


                level.textContent =
                    alertData.level;


                const reason =
                    document.createElement(
                        "td"
                    );


                reason.textContent =
                    alertData.reason;


                row.appendChild(time);

                row.appendChild(score);

                row.appendChild(level);

                row.appendChild(reason);


                alertsTable.appendChild(row);

            }
        );

    }

    catch (error) {

        console.error(
            "Alerts error:",
            error
        );

    }

}


// ============================================================
// UPDATE COMPLETE DASHBOARD
// ============================================================

async function updateDashboard() {

    await updateStatus();

    await updateSuspiciousFiles();

    await updateEvents();

    await updateAlerts();

}


// ============================================================
// FIRST LOAD
// ============================================================

updateDashboard();


// ============================================================
// REFRESH EVERY 1 SECOND
// ============================================================

setInterval(
    updateDashboard,
    1000
);
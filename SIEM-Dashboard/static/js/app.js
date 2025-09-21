document.addEventListener('DOMContentLoaded', () => {
    const socket = io.connect(location.protocol + '//' + document.domain + ':' + location.port);

    const logsList = document.getElementById('logs-list');
    const alertsList = document.getElementById('alerts-list');
    const MAX_LOGS = 100; // Limit the number of logs displayed to prevent browser lag

    function addLogEntry(listElement, logData, isAlert = false) {
        const listItem = document.createElement('li');
        listItem.textContent = `${logData.timestamp} | ${logData.source_ip} | ${logData.message}`;
        if (isAlert) {
            listItem.classList.add('alert');
        }
        
        // Add to the top of the list
        listElement.prepend(listItem);

        // Trim the list if it gets too long
        if (listElement.children.length > MAX_LOGS) {
            listElement.removeChild(listElement.lastChild);
        }
    }

    socket.on('new_log', (log) => {
        addLogEntry(logsList, log);
    });

    socket.on('new_alert', (alert) => {
        addLogEntry(alertsList, alert, true);
    });
});
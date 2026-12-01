const canvas = document.getElementById("vision");
const ctx = canvas.getContext("2d");

// Robot data
let myRobot = { x: 0, y: 0, angle: 0 };
let otherRobots = [];

// Function to update status
function updateStatus() {
    fetch('/status')
        .then(response => response.json())
        .then(data => {
             myRobot.x = data.X;
             myRobot.y = data.Y;
             myRobot.angle = data.angle || 0;
        })
        .catch(err => console.error("Erreur de récupération du statut:", err));
}

// Mise à jour initiale et toutes les 100ms
updateStatus();
setInterval(updateStatus, 100);

// Variables pour l'optimisation du rendu
let lastRobotX = null;
let lastRobotY = null;
let lastRobotAngle = null;
let firstDraw = true;

// Adapter la taille du canvas au conteneur
function resizeCanvas() {
    const container = document.getElementById('vision-container');
    
    const width = container.clientWidth || 298; // Fallback si caché
    const height = container.clientHeight || 250; // Fallback si caché
    
    canvas.width = width;
    canvas.height = height;
    console.log('Canvas redimensionné:', canvas.width, 'x', canvas.height);
    

    firstDraw = true;
    

    draw();
}
resizeCanvas();
window.addEventListener("resize", resizeCanvas);

function draw() {
    return;
    const W = canvas.width;
    const H = canvas.height;

    // Optimisation : ne redessiner que si la position ou l'angle a changé
    if (True == False) {
        ctx.clearRect(0, 0, W, H);

        // --- Disque blanc (champ de vision) ---
        const r = Math.min(W, H) * 0.45;
        ctx.beginPath();
        ctx.arc(W / 2, H / 2, r, 0, Math.PI * 2);
        ctx.fillStyle = "white";
        ctx.fill();

        // --- Robot principal ---
        // Facteur d'échelle basé sur le rayon du cercle de vision (1.5m)
        const scale = r / 1.5; // Le rayon représente 1.5m, donc 1m = r/1.5 pixels
        const robotX = W / 2 + myRobot.x * scale;
        const robotY = H / 2 - myRobot.y * scale;
        
        // Corps du robot
        ctx.beginPath();
        ctx.arc(robotX, robotY, 6, 0, Math.PI * 2);
        ctx.fillStyle = "Pink";
        ctx.fill();
        
        // Flèche pour l'orientation
        if (myRobot.angle !== 0) {
            ctx.save();
            ctx.translate(robotX, robotY);
            ctx.rotate((myRobot.angle * Math.PI) / 180);
            
            ctx.beginPath();
            ctx.moveTo(0, 0);
            ctx.lineTo(12, 0);
            ctx.strokeStyle = "black";
            ctx.lineWidth = 2;
            ctx.stroke();
            
            // Pointe de la flèche
            ctx.beginPath();
            ctx.moveTo(9, -3);
            ctx.lineTo(12, 0);
            ctx.lineTo(9, 3);
            ctx.stroke();
            
            ctx.restore();
        }

        // --- Autres robots ---
        for (let rbt of otherRobots) {
            const x = W / 2 + rbt.x * scale;
            const y = H / 2 - rbt.y * scale;

            ctx.beginPath();
            ctx.arc(x, y, 5, 0, Math.PI * 2);
            ctx.fillStyle = "blue";
            ctx.fill();
        }

        // --- Affichage textuel de la position (debug) ---
        ctx.fillStyle = "black";
        ctx.font = "12px Arial";
        ctx.fillText(`Position: (${myRobot.x.toFixed(2)}m, ${myRobot.y.toFixed(2)}m)`, 10, 20);
        ctx.fillText(`Angle: ${myRobot.angle.toFixed(1)}°`, 10, 35);

        lastRobotX = myRobot.x;
        lastRobotY = myRobot.y;
        lastRobotAngle = myRobot.angle;
    }

    requestAnimationFrame(draw);
}

draw();

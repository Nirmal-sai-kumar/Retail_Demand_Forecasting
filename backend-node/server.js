import express from "express";
import session from "express-session";
import cors from "cors";
import path from "path";
import multer from "multer";
import fs from "fs";
import axios from "axios";
import dotenv from "dotenv";

dotenv.config();

const app = express();
const __dirname = path.resolve();

const FRONTEND_DIR = path.join(__dirname, "frontend");
const DATASET_DIR = path.join(__dirname, "dataset");
const GRAPHS_DIR = path.join(__dirname, "graphs");

fs.mkdirSync(DATASET_DIR, { recursive: true });
fs.mkdirSync(GRAPHS_DIR, { recursive: true });

const PORT = process.env.PORT || 5000;
const ML_SERVICE_URL = process.env.ML_SERVICE_URL || "http://ml-python:5001";

app.use(cors());
app.use(express.json());
app.use(express.urlencoded({ extended: true }));
app.use(
  session({
    secret: process.env.SESSION_SECRET || "retail_secret_key",
    resave: false,
    saveUninitialized: false,
    cookie: { maxAge: 3600 * 1000 }
  })
);

// Simple file-based users; for demo parity with Flask version
const USER_FILE = path.join(__dirname, "users.csv");
if (!fs.existsSync(USER_FILE)) {
  fs.writeFileSync(USER_FILE, "username,password\n", "utf8");
}

// Multer setup for uploads
const storage = multer.diskStorage({
  destination: function (req, file, cb) {
    cb(null, DATASET_DIR);
  },
  filename: function (req, file, cb) {
    const unique = Date.now() + "-" + Math.round(Math.random() * 1e9);
    const ext = path.extname(file.originalname);
    cb(null, "upload-" + unique + ext);
  }
});

const upload = multer({ storage });

function requireAuth(req, res, next) {
  if (req.session?.loggedIn) return next();
  return res.redirect("/login.html");
}

function requireAuthApi(req, res, next) {
  if (req.session?.loggedIn) return next();
  return res.status(401).json({ error: "Not logged in" });
}

// Protected UI entrypoints (login/register remain public via static hosting)
app.get(["/", "/index.html", "/result.html"], requireAuth, (req, res) => {
  const page = req.path === "/" ? "index.html" : req.path.slice(1);
  return res.sendFile(path.join(FRONTEND_DIR, page));
});

// Serve static frontend files
app.use(express.static(FRONTEND_DIR));
app.use("/graphs", requireAuth, express.static(GRAPHS_DIR));

app.post("/api/register", (req, res) => {
  const { username, password, confirm } = req.body;
  if (!username || !password || !confirm) {
    return res.status(400).json({ error: "Missing fields" });
  }
  if (password !== confirm) {
    return res.status(400).json({ error: "Passwords do not match" });
  }

  const csv = fs.readFileSync(USER_FILE, "utf8");
  const lines = csv.trim().split(/\r?\n/);
  const exists = lines.some((line, idx) => idx > 0 && line.split(",")[0] === username);
  if (exists) return res.status(400).json({ error: "User already exists" });

  fs.appendFileSync(USER_FILE, `${username},${password}\n`);
  return res.json({ success: true });
});

app.post("/api/login", (req, res) => {
  const { username, password } = req.body;
  if (!username || !password) return res.status(400).json({ error: "Missing credentials" });

  const csv = fs.readFileSync(USER_FILE, "utf8");
  const lines = csv.trim().split(/\r?\n/);
  const valid = lines.some((line, idx) => {
    if (idx === 0) return false;
    const [u, p] = line.split(",");
    return u === username && p === password;
  });

  if (!valid) return res.status(401).json({ error: "Invalid credentials" });

  req.session.loggedIn = true;
  req.session.user = username;
  return res.json({ success: true });
});

app.post("/api/logout", (req, res) => {
  req.session?.destroy(() => {
    res.json({ success: true });
  });
});

app.post("/api/upload", requireAuthApi, upload.single("file"), async (req, res) => {
  try {
    const months = parseInt(req.body.months, 10);
    if (!months || months < 1 || months > 12) {
      return res.status(400).json({ error: "months must be between 1 and 12" });
    }

    const filename = path.basename(req.file.filename);

    // Call ML service for prediction
    const response = await axios.post(`${ML_SERVICE_URL}/predict`, {
      filename,
      months,
    });

    return res.json(response.data);
  } catch (err) {
    console.error(err);
    if (err.response) {
      return res.status(err.response.status).json(err.response.data);
    }
    return res.status(500).json({ error: "Upload or prediction failed" });
  }
});

// Fallback to index
app.get("*", (req, res) => {
  if (req.session?.loggedIn) {
    return res.sendFile(path.join(FRONTEND_DIR, "index.html"));
  }
  return res.redirect("/login.html");
});

app.listen(PORT, () => {
  console.log(`Backend running on port ${PORT}`);
});

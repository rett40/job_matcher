const express = require("express");
const router = express.Router();
const { applyToJob, listApplicationsForRecruiter, updateApplicationStatus, listApplicationsForCandidate } = require('../controllers/applicationController');
const uploadCV = require("../middleware/uploadCV");
const { authenticateToken } = require("../middleware/auth");

router.post("/:jobId/apply", authenticateToken, uploadCV.single("cv"), applyToJob);

router.get("/my-applications", authenticateToken, listApplicationsForCandidate);

router.get("/recruiter", authenticateToken, listApplicationsForRecruiter);

router.put("/:id/status", authenticateToken, updateApplicationStatus);
router.get("/job/:jobId", authenticateToken, listApplicationsForRecruiter);
module.exports = router;

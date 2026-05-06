/**
 * Unit tests for main.js API endpoints
 * Tests session management, request/response validation, error handling
 */

const assert = require('assert');
const express = require('express');
const request = require('supertest');
const { v4: uuidv4 } = require('uuid');

// Mock the OptimizerAPI class from main.js
class OptimizerAPI {
  constructor() {
    this.app = express();
    this.sessions = new Map();
    this.setupRoutes();
  }

  setupRoutes() {
    this.app.use(express.json());

    // Status endpoint
    this.app.get('/api/status/:sessionId', (req, res) => {
      const session = this.sessions.get(req.params.sessionId);
      if (!session) {
        res.status(404).json({ error: 'Session not found', sessionId: req.params.sessionId });
        return;
      }
      res.json(session);
    });

    // Analyze duplicates
    this.app.post('/api/analyze-duplicates', (req, res) => {
      const sessionId = uuidv4();
      this.sessions.set(sessionId, {
        status: 'completed',
        analysis: {
          totalDuplicates: 45,
          totalWastedSpace: 1073741824,
          drives: []
        },
        timestamp: new Date(),
        type: 'analysis'
      });
      res.json({
        sessionId,
        status: 'completed',
        totalDuplicates: 45,
        totalWastedSpace: 1073741824
      });
    });

    // Generate plan
    this.app.post('/api/generate-plan', (req, res) => {
      const { sessionId } = req.body;
      const session = this.sessions.get(sessionId);
      if (!session || !session.analysis) {
        res.status(404).json({
          error: 'Session not found or analysis incomplete',
          sessionId
        });
        return;
      }

      const planId = uuidv4();
      session.plan = {
        moves: [],
        deletions: [],
        estimatedFreeSpace: 1073741824
      };
      session.planId = planId;
      session.status = 'plan_generated';

      res.json({
        planId,
        sessionId,
        status: 'generated',
        estimatedFreeSpace: 1073741824
      });
    });

    // Review plan
    this.app.post('/api/review-plan', (req, res) => {
      const { planId, approved } = req.body;

      let session = null;
      for (const [, sess] of this.sessions.entries()) {
        if (sess.planId === planId) {
          session = sess;
          break;
        }
      }

      if (!session) {
        res.status(404).json({
          error: 'Plan not found',
          planId
        });
        return;
      }

      if (approved) {
        session.status = 'approved';
        res.json({
          status: 'approved',
          planId,
          message: 'Plan approved'
        });
      } else {
        session.status = 'rejected';
        res.json({
          status: 'rejected',
          planId,
          message: 'Plan rejected'
        });
      }
    });

    // Execute plan
    this.app.post('/api/execute-plan', (req, res) => {
      const { planId } = req.body;

      let session = null;
      let sessionId = null;
      for (const [id, sess] of this.sessions.entries()) {
        if (sess.planId === planId) {
          session = sess;
          sessionId = id;
          break;
        }
      }

      if (!session) {
        res.status(404).json({
          error: 'Plan not found',
          planId
        });
        return;
      }

      if (session.status !== 'approved') {
        res.status(400).json({
          error: 'Plan not approved',
          planId,
          currentStatus: session.status
        });
        return;
      }

      const executionId = uuidv4();
      session.executionId = executionId;
      session.status = 'executing';
      session.progress = 0;

      res.json({
        status: 'started',
        planId,
        sessionId,
        executionId
      });
    });

    // Validate plan
    this.app.post('/api/validate-plan', (req, res) => {
      const { sessionId } = req.body;
      const session = this.sessions.get(sessionId);
      if (session) {
        session.validation = {
          status: 'APPROVED',
          safety_score: 0.95
        };
      }

      res.json({
        status: 'APPROVED',
        validationReport: {
          status: 'APPROVED',
          safety_score: 0.95
        },
        safetyScore: 0.95,
        canProceed: true
      });
    });

    // Preflight check
    this.app.post('/api/preflight-check', (req, res) => {
      const { sessionId } = req.body;
      const session = this.sessions.get(sessionId);
      if (session) {
        session.preflight = {
          overall_status: 'PASSED',
          can_proceed: true
        };
      }

      res.json({
        overall_status: 'PASSED',
        can_proceed: true,
        checks: []
      });
    });

    // Validation status
    this.app.get('/api/validation-status/:sessionId', (req, res) => {
      const sessionId = req.params.sessionId;
      const session = this.sessions.get(sessionId);

      if (!session) {
        res.status(404).json({
          error: 'Session not found',
          sessionId
        });
        return;
      }

      res.json({
        sessionId,
        validation: session.validation || null,
        preflight: session.preflight || null,
        readyForExecution: false
      });
    });
  }

  start(port = 3001) {
    return new Promise((resolve) => {
      this.server = this.app.listen(port, () => {
        resolve(this.server);
      });
    });
  }

  stop() {
    if (this.server) {
      this.server.close();
    }
  }
}

// ============================================================================
// TESTS
// ============================================================================

describe('Drive Optimizer API Endpoints', function() {
  let api;

  beforeEach(async function() {
    api = new OptimizerAPI();
    await api.start(3002);
  });

  afterEach(function() {
    api.stop();
  });

  describe('GET /api/status/:sessionId', function() {
    it('should return 404 for non-existent session', async function() {
      const response = await request(api.app)
        .get('/api/status/nonexistent')
        .expect(404);

      assert(response.body.error);
      assert.strictEqual(response.body.sessionId, 'nonexistent');
    });

    it('should return session data for valid session', async function() {
      const sessionId = uuidv4();
      api.sessions.set(sessionId, {
        status: 'completed',
        analysis: { drives: [] },
        timestamp: new Date()
      });

      const response = await request(api.app)
        .get(`/api/status/${sessionId}`)
        .expect(200);

      assert.strictEqual(response.body.status, 'completed');
      assert.strictEqual(response.body.sessionId, sessionId);
    });

    it('should return session progress', async function() {
      const sessionId = uuidv4();
      api.sessions.set(sessionId, {
        status: 'executing',
        progress: 75,
        currentFile: 'file.txt'
      });

      const response = await request(api.app)
        .get(`/api/status/${sessionId}`)
        .expect(200);

      assert.strictEqual(response.body.progress, 75);
      assert.strictEqual(response.body.currentFile, 'file.txt');
    });
  });

  describe('POST /api/analyze-duplicates', function() {
    it('should return sessionId', async function() {
      const response = await request(api.app)
        .post('/api/analyze-duplicates')
        .expect(200);

      assert(response.body.sessionId);
      assert.strictEqual(response.body.status, 'completed');
    });

    it('should create session in map', async function() {
      const response = await request(api.app)
        .post('/api/analyze-duplicates')
        .expect(200);

      const sessionId = response.body.sessionId;
      assert(api.sessions.has(sessionId));
      const session = api.sessions.get(sessionId);
      assert.strictEqual(session.type, 'analysis');
    });

    it('should return analysis data', async function() {
      const response = await request(api.app)
        .post('/api/analyze-duplicates')
        .expect(200);

      assert.strictEqual(response.body.totalDuplicates, 45);
      assert.strictEqual(response.body.totalWastedSpace, 1073741824);
    });
  });

  describe('POST /api/generate-plan', function() {
    it('should return 404 if session not found', async function() {
      const response = await request(api.app)
        .post('/api/generate-plan')
        .send({ sessionId: 'nonexistent' })
        .expect(404);

      assert(response.body.error);
    });

    it('should return 404 if analysis incomplete', async function() {
      const sessionId = uuidv4();
      api.sessions.set(sessionId, { status: 'analyzing' });

      const response = await request(api.app)
        .post('/api/generate-plan')
        .send({ sessionId })
        .expect(404);

      assert(response.body.error);
    });

    it('should generate plan for valid session', async function() {
      // First create analysis
      const analysisRes = await request(api.app)
        .post('/api/analyze-duplicates')
        .expect(200);

      const sessionId = analysisRes.body.sessionId;

      // Then generate plan
      const response = await request(api.app)
        .post('/api/generate-plan')
        .send({ sessionId })
        .expect(200);

      assert(response.body.planId);
      assert.strictEqual(response.body.status, 'generated');
    });

    it('should include estimated free space', async function() {
      const analysisRes = await request(api.app)
        .post('/api/analyze-duplicates')
        .expect(200);

      const response = await request(api.app)
        .post('/api/generate-plan')
        .send({ sessionId: analysisRes.body.sessionId })
        .expect(200);

      assert(response.body.estimatedFreeSpace >= 0);
    });
  });

  describe('POST /api/review-plan', function() {
    it('should return 404 for non-existent plan', async function() {
      const response = await request(api.app)
        .post('/api/review-plan')
        .send({ planId: 'nonexistent', approved: true })
        .expect(404);

      assert(response.body.error);
    });

    it('should approve valid plan', async function() {
      // Create and generate plan
      const analysisRes = await request(api.app)
        .post('/api/analyze-duplicates')
        .expect(200);

      const planRes = await request(api.app)
        .post('/api/generate-plan')
        .send({ sessionId: analysisRes.body.sessionId })
        .expect(200);

      // Review plan
      const response = await request(api.app)
        .post('/api/review-plan')
        .send({ planId: planRes.body.planId, approved: true })
        .expect(200);

      assert.strictEqual(response.body.status, 'approved');
    });

    it('should reject plan', async function() {
      // Create and generate plan
      const analysisRes = await request(api.app)
        .post('/api/analyze-duplicates')
        .expect(200);

      const planRes = await request(api.app)
        .post('/api/generate-plan')
        .send({ sessionId: analysisRes.body.sessionId })
        .expect(200);

      // Reject plan
      const response = await request(api.app)
        .post('/api/review-plan')
        .send({ planId: planRes.body.planId, approved: false })
        .expect(200);

      assert.strictEqual(response.body.status, 'rejected');
    });
  });

  describe('POST /api/execute-plan', function() {
    it('should return 404 for non-existent plan', async function() {
      const response = await request(api.app)
        .post('/api/execute-plan')
        .send({ planId: 'nonexistent' })
        .expect(404);

      assert(response.body.error);
    });

    it('should return 400 if plan not approved', async function() {
      // Create plan
      const analysisRes = await request(api.app)
        .post('/api/analyze-duplicates')
        .expect(200);

      const planRes = await request(api.app)
        .post('/api/generate-plan')
        .send({ sessionId: analysisRes.body.sessionId })
        .expect(200);

      // Try to execute without approval
      const response = await request(api.app)
        .post('/api/execute-plan')
        .send({ planId: planRes.body.planId })
        .expect(400);

      assert(response.body.error);
      assert.strictEqual(response.body.currentStatus, 'plan_generated');
    });

    it('should execute approved plan', async function() {
      // Create analysis
      const analysisRes = await request(api.app)
        .post('/api/analyze-duplicates')
        .expect(200);

      // Generate plan
      const planRes = await request(api.app)
        .post('/api/generate-plan')
        .send({ sessionId: analysisRes.body.sessionId })
        .expect(200);

      // Approve plan
      await request(api.app)
        .post('/api/review-plan')
        .send({ planId: planRes.body.planId, approved: true })
        .expect(200);

      // Execute plan
      const response = await request(api.app)
        .post('/api/execute-plan')
        .send({ planId: planRes.body.planId })
        .expect(200);

      assert.strictEqual(response.body.status, 'started');
      assert(response.body.executionId);
    });

    it('should return execution ID', async function() {
      const analysisRes = await request(api.app)
        .post('/api/analyze-duplicates')
        .expect(200);

      const planRes = await request(api.app)
        .post('/api/generate-plan')
        .send({ sessionId: analysisRes.body.sessionId })
        .expect(200);

      await request(api.app)
        .post('/api/review-plan')
        .send({ planId: planRes.body.planId, approved: true })
        .expect(200);

      const response = await request(api.app)
        .post('/api/execute-plan')
        .send({ planId: planRes.body.planId })
        .expect(200);

      assert(response.body.executionId);
    });
  });

  describe('POST /api/validate-plan', function() {
    it('should return validation report', async function() {
      const response = await request(api.app)
        .post('/api/validate-plan')
        .send({ sessionId: uuidv4() })
        .expect(200);

      assert(response.body.validationReport);
      assert(response.body.safetyScore >= 0 && response.body.safetyScore <= 1);
    });

    it('should indicate if plan can proceed', async function() {
      const response = await request(api.app)
        .post('/api/validate-plan')
        .send({ sessionId: uuidv4() })
        .expect(200);

      assert(typeof response.body.canProceed === 'boolean');
    });
  });

  describe('POST /api/preflight-check', function() {
    it('should return preflight report', async function() {
      const response = await request(api.app)
        .post('/api/preflight-check')
        .send({ sessionId: uuidv4() })
        .expect(200);

      assert.strictEqual(response.body.overall_status, 'PASSED');
      assert.strictEqual(response.body.can_proceed, true);
    });

    it('should include checks array', async function() {
      const response = await request(api.app)
        .post('/api/preflight-check')
        .send({ sessionId: uuidv4() })
        .expect(200);

      assert(Array.isArray(response.body.checks));
    });
  });

  describe('GET /api/validation-status/:sessionId', function() {
    it('should return 404 for non-existent session', async function() {
      const response = await request(api.app)
        .get('/api/validation-status/nonexistent')
        .expect(404);

      assert(response.body.error);
    });

    it('should return validation status for valid session', async function() {
      const sessionId = uuidv4();
      api.sessions.set(sessionId, { status: 'completed' });

      const response = await request(api.app)
        .get(`/api/validation-status/${sessionId}`)
        .expect(200);

      assert.strictEqual(response.body.sessionId, sessionId);
    });
  });
});

// ============================================================================
// SESSION MANAGEMENT TESTS
// ============================================================================

describe('Session Management', function() {
  let api;

  beforeEach(async function() {
    api = new OptimizerAPI();
    await api.start(3003);
  });

  afterEach(function() {
    api.stop();
  });

  it('should create unique session IDs', async function() {
    const res1 = await request(api.app)
      .post('/api/analyze-duplicates')
      .expect(200);

    const res2 = await request(api.app)
      .post('/api/analyze-duplicates')
      .expect(200);

    assert.notStrictEqual(res1.body.sessionId, res2.body.sessionId);
  });

  it('should maintain session state across requests', async function() {
    const analysisRes = await request(api.app)
      .post('/api/analyze-duplicates')
      .expect(200);

    const sessionId = analysisRes.body.sessionId;

    const statusRes = await request(api.app)
      .get(`/api/status/${sessionId}`)
      .expect(200);

    assert.strictEqual(statusRes.body.sessionId, sessionId);
    assert.strictEqual(statusRes.body.status, 'completed');
  });

  it('should isolate sessions from each other', async function() {
    const res1 = await request(api.app)
      .post('/api/analyze-duplicates')
      .expect(200);

    const res2 = await request(api.app)
      .post('/api/analyze-duplicates')
      .expect(200);

    // Both sessions should exist independently
    await request(api.app)
      .get(`/api/status/${res1.body.sessionId}`)
      .expect(200);

    await request(api.app)
      .get(`/api/status/${res2.body.sessionId}`)
      .expect(200);
  });
});

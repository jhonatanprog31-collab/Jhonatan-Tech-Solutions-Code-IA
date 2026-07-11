// CHECKPOINT 5 - PARTE 4: Rust SDK (3h)

// sdks/sdk-rust/Cargo.toml
[package]
name = "jhonatan-tech-sdk"
version = "1.0.0"
edition = "2021"
authors = ["Jhonatan Tech Solutions"]
description = "Official Rust SDK for Jhonatan Tech Solutions Code IA"
license = "MIT"
repository = "https://github.com/jhonatan-tech/sdk-rust"

[dependencies]
tokio = { version = "1", features = ["full"] }
reqwest = { version = "0.11", features = ["json"] }
serde = { version = "1.0", features = ["derive"] }
serde_json = "1.0"
thiserror = "1.0"
log = "0.4"
env_logger = "0.11"

[dev-dependencies]
tokio-test = "0.4"

// sdks/sdk-rust/src/lib.rs
pub mod client;
pub mod models;
pub mod errors;

pub use client::Client;
pub use models::{CodeGenerationRequest, CodeAnalysisResult, Project};
pub use errors::{JhonatanTechError, Result};

// sdks/sdk-rust/src/client.rs
use crate::{
    errors::{JhonatanTechError, Result},
    models::*,
};
use reqwest::{Client as HttpClient, StatusCode};
use serde_json::json;

pub struct Client {
    api_key: Option<String>,
    base_url: String,
    http_client: HttpClient,
}

impl Client {
    pub fn new(api_key: Option<String>, base_url: Option<String>) -> Self {
        let base_url = base_url.unwrap_or_else(|| "http://localhost:8000/api".to_string());

        let mut headers = reqwest::header::HeaderMap::new();
        headers.insert(
            reqwest::header::CONTENT_TYPE,
            "application/json".parse().unwrap(),
        );

        let http_client = HttpClient::builder()
            .default_headers(headers)
            .timeout(std::time::Duration::from_secs(30))
            .build()
            .unwrap();

        Self {
            api_key,
            base_url,
            http_client,
        }
    }

    async fn post_with_auth(&self, endpoint: &str, body: serde_json::Value) -> Result<String> {
        let url = format!("{}{}", self.base_url, endpoint);

        let mut request = self.http_client.post(&url).json(&body);

        if let Some(api_key) = &self.api_key {
            request = request.header("Authorization", format!("Bearer {}", api_key));
        }

        let response = request.send().await?;

        match response.status() {
            StatusCode::OK => Ok(response.text().await?),
            StatusCode::UNAUTHORIZED => Err(JhonatanTechError::Unauthorized),
            StatusCode::UNPROCESSABLE_ENTITY => Err(JhonatanTechError::Validation),
            StatusCode::NOT_FOUND => Err(JhonatanTechError::NotFound),
            StatusCode::TOO_MANY_REQUESTS => Err(JhonatanTechError::RateLimit),
            _ => Err(JhonatanTechError::ApiError),
        }
    }

    pub async fn generate_code(
        &self,
        prompt: &str,
        language: &str,
        framework: Option<&str>,
    ) -> Result<CodeGenerationResult> {
        let body = json!({
            "prompt": prompt,
            "language": language,
            "framework": framework,
        });

        let response = self.post_with_auth("/v1/agents/generate", body).await?;
        serde_json::from_str(&response).map_err(|_| JhonatanTechError::ParseError)
    }

    pub async fn analyze_code(&self, code: &str, language: &str) -> Result<CodeAnalysisResult> {
        let body = json!({
            "code": code,
            "language": language,
        });

        let response = self.post_with_auth("/v1/agents/analyze", body).await?;
        serde_json::from_str(&response).map_err(|_| JhonatanTechError::ParseError)
    }

    pub async fn refactor_code(
        &self,
        code: &str,
        language: &str,
        focus: Option<&str>,
    ) -> Result<String> {
        let body = json!({
            "code": code,
            "language": language,
            "focus": focus,
        });

        let response = self.post_with_auth("/v1/agents/refactor", body).await?;
        let json: serde_json::Value = serde_json::from_str(&response)?;

        json["refactored_code"]
            .as_str()
            .map(|s| s.to_string())
            .ok_or(JhonatanTechError::ParseError)
    }

    pub async fn generate_tests(&self, code: &str, language: &str) -> Result<String> {
        let body = json!({
            "code": code,
            "language": language,
        });

        let response = self.post_with_auth("/v1/agents/generate-tests", body).await?;
        let json: serde_json::Value = serde_json::from_str(&response)?;

        json["tests"]
            .as_str()
            .map(|s| s.to_string())
            .ok_or(JhonatanTechError::ParseError)
    }

    pub async fn generate_documentation(&self, code: &str, language: &str) -> Result<String> {
        let body = json!({
            "code": code,
            "language": language,
        });

        let response = self.post_with_auth("/v1/agents/generate-docs", body).await?;
        let json: serde_json::Value = serde_json::from_str(&response)?;

        json["documentation"]
            .as_str()
            .map(|s| s.to_string())
            .ok_or(JhonatanTechError::ParseError)
    }
}

// sdks/sdk-rust/src/models.rs
use serde::{Deserialize, Serialize};

#[derive(Debug, Serialize, Deserialize)]
pub struct CodeGenerationRequest {
    pub prompt: String,
    pub language: String,
    pub framework: Option<String>,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct CodeGenerationResult {
    pub code: String,
    pub metadata: std::collections::HashMap<String, serde_json::Value>,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct CodeAnalysisResult {
    pub complexity: String,
    pub quality_score: f64,
    pub issues: Vec<Issue>,
    pub recommendations: Vec<String>,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct Issue {
    pub line: u32,
    #[serde(rename = "type")]
    pub issue_type: String,
    pub message: String,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct Project {
    pub id: String,
    pub name: String,
    pub description: Option<String>,
    pub created_at: String,
    pub updated_at: String,
}

// sdks/sdk-rust/src/errors.rs
use thiserror::Error;

pub type Result<T> = std::result::Result<T, JhonatanTechError>;

#[derive(Debug, Error)]
pub enum JhonatanTechError {
    #[error("Unauthorized")]
    Unauthorized,

    #[error("Validation error")]
    Validation,

    #[error("Not found")]
    NotFound,

    #[error("Rate limit exceeded")]
    RateLimit,

    #[error("API error")]
    ApiError,

    #[error("Parse error")]
    ParseError,

    #[error("Request error: {0}")]
    Request(#[from] reqwest::Error),

    #[error("JSON error: {0}")]
    Json(#[from] serde_json::Error),
}

// ============================================
// CHECKPOINT 5 - PARTE 5: Load Testing (k6)
// ============================================

// load-tests/k6-config.js
import http from 'k6/http';
import { check, group, sleep } from 'k6';
import { Rate, Trend } from 'k6/metrics';

export const options = {
  stages: [
    { duration: '2m', target: 100 },
    { duration: '5m', target: 500 },
    { duration: '5m', target: 1000 },
    { duration: '2m', target: 0 },
  ],
  thresholds: {
    http_req_duration: ['p(95)<500', 'p(99)<1000'],
    http_req_failed: ['rate<0.1'],
  },
};

// Custom metrics
const apiDuration = new Trend('api_duration');
const apiErrors = new Rate('api_errors');

const BASE_URL = 'http://localhost:8000/api';
const API_KEY = 'test-api-key';

export default function () {
  const headers = {
    'Content-Type': 'application/json',
    'Authorization': `Bearer ${API_KEY}`,
  };

  // Test 1: Code Generation
  group('Code Generation', () => {
    const payload = JSON.stringify({
      prompt: 'Create REST API endpoint',
      language: 'python',
      framework: 'FastAPI',
    });

    const res = http.post(`${BASE_URL}/v1/agents/generate`, payload, { headers });

    apiDuration.add(res.timings.duration);
    apiErrors.add(res.status !== 200);

    check(res, {
      'status is 200': (r) => r.status === 200,
      'has code': (r) => r.json('code') !== undefined,
      'response time < 500ms': (r) => r.timings.duration < 500,
    });
  });

  sleep(1);

  // Test 2: Code Analysis
  group('Code Analysis', () => {
    const payload = JSON.stringify({
      code: 'def hello(): print("world")',
      language: 'python',
    });

    const res = http.post(`${BASE_URL}/v1/agents/analyze`, payload, { headers });

    apiDuration.add(res.timings.duration);
    apiErrors.add(res.status !== 200);

    check(res, {
      'status is 200': (r) => r.status === 200,
      'has quality_score': (r) => r.json('quality_score') !== undefined,
    });
  });

  sleep(1);

  // Test 3: Get Projects
  group('Projects List', () => {
    const res = http.get(`${BASE_URL}/v1/projects`, { headers });

    apiDuration.add(res.timings.duration);
    apiErrors.add(res.status !== 200);

    check(res, {
      'status is 200': (r) => r.status === 200,
      'has projects': (r) => r.json('projects') !== undefined,
    });
  });

  sleep(1);

  // Test 4: Create Project
  group('Project Creation', () => {
    const payload = JSON.stringify({
      name: `Project ${Date.now()}`,
      description: 'Load test project',
    });

    const res = http.post(`${BASE_URL}/v1/projects`, payload, { headers });

    apiDuration.add(res.timings.duration);
    apiErrors.add(res.status !== 200);

    check(res, {
      'status is 200': (r) => r.status === 200,
      'has project id': (r) => r.json('id') !== undefined,
    });
  });

  sleep(2);
}

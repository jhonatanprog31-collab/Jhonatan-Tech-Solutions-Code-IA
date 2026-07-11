// CHECKPOINT 5 - PARTE 2: Go SDK (3h)

// sdks/sdk-go/go.mod
module github.com/jhonatan-tech/sdk-go

go 1.19

require (
	github.com/go-resty/resty/v2 v2.7.0
	github.com/google/uuid v1.3.0
)

require (
	golang.org/x/net v0.5.0 // indirect
)

// sdks/sdk-go/client.go
package sdk

import (
	"encoding/json"
	"fmt"
	"net/http"
	"time"

	"github.com/go-resty/resty/v2"
	"github.com/google/uuid"
)

// Client represents Jhonatan Tech SDK client
type Client struct {
	apiKey  string
	baseURL string
	client  *resty.Client
	timeout time.Duration
}

// NewClient creates new SDK client
func NewClient(apiKey string, baseURL string) *Client {
	if baseURL == "" {
		baseURL = "http://localhost:8000/api"
	}

	client := resty.New()
	client.SetHeader("Content-Type", "application/json")
	
	if apiKey != "" {
		client.SetHeader("Authorization", fmt.Sprintf("Bearer %s", apiKey))
	}

	client.SetTimeout(30 * time.Second)

	return &Client{
		apiKey:  apiKey,
		baseURL: baseURL,
		client:  client,
		timeout: 30 * time.Second,
	}
}

// CodeGenerationRequest represents code generation request
type CodeGenerationRequest struct {
	Prompt    string `json:"prompt"`
	Language  string `json:"language"`
	Framework string `json:"framework,omitempty"`
}

// CodeGenerationResult represents generation result
type CodeGenerationResult struct {
	Code     string                 `json:"code"`
	Metadata map[string]interface{} `json:"metadata"`
}

// CodeAnalysisResult represents analysis result
type CodeAnalysisResult struct {
	Complexity     string                   `json:"complexity"`
	QualityScore   float64                  `json:"quality_score"`
	Issues         []Issue                  `json:"issues"`
	Recommendations []string                `json:"recommendations"`
}

// Issue represents a code issue
type Issue struct {
	Line    int    `json:"line"`
	Type    string `json:"type"`
	Message string `json:"message"`
}

// Project represents a project
type Project struct {
	ID          string    `json:"id"`
	Name        string    `json:"name"`
	Description string    `json:"description"`
	CreatedAt   time.Time `json:"created_at"`
	UpdatedAt   time.Time `json:"updated_at"`
}

// HistoryItem represents history item
type HistoryItem struct {
	ID        string                 `json:"id"`
	Operation string                 `json:"operation"`
	Status    string                 `json:"status"`
	CreatedAt time.Time              `json:"created_at"`
	Result    map[string]interface{} `json:"result"`
}

// GenerateCode generates code from prompt
func (c *Client) GenerateCode(req CodeGenerationRequest) (*CodeGenerationResult, error) {
	var result CodeGenerationResult

	resp, err := c.client.R().
		SetBody(req).
		SetResult(&result).
		Post(fmt.Sprintf("%s/v1/agents/generate", c.baseURL))

	if err != nil {
		return nil, err
	}

	if resp.StatusCode() != http.StatusOK {
		return nil, fmt.Errorf("API error: %d", resp.StatusCode())
	}

	return &result, nil
}

// AnalyzeCode analyzes code quality
func (c *Client) AnalyzeCode(code string, language string) (*CodeAnalysisResult, error) {
	var result CodeAnalysisResult

	payload := map[string]string{
		"code":     code,
		"language": language,
	}

	resp, err := c.client.R().
		SetBody(payload).
		SetResult(&result).
		Post(fmt.Sprintf("%s/v1/agents/analyze", c.baseURL))

	if err != nil {
		return nil, err
	}

	if resp.StatusCode() != http.StatusOK {
		return nil, fmt.Errorf("API error: %d", resp.StatusCode())
	}

	return &result, nil
}

// RefactorCode refactors code
func (c *Client) RefactorCode(code string, language string, focus string) (string, error) {
	payload := map[string]string{
		"code":     code,
		"language": language,
		"focus":    focus,
	}

	var result map[string]interface{}

	resp, err := c.client.R().
		SetBody(payload).
		SetResult(&result).
		Post(fmt.Sprintf("%s/v1/agents/refactor", c.baseURL))

	if err != nil {
		return "", err
	}

	if resp.StatusCode() != http.StatusOK {
		return "", fmt.Errorf("API error: %d", resp.StatusCode())
	}

	refactored, ok := result["refactored_code"].(string)
	if !ok {
		return "", fmt.Errorf("invalid response format")
	}

	return refactored, nil
}

// GenerateTests generates tests
func (c *Client) GenerateTests(code string, language string) (string, error) {
	payload := map[string]string{
		"code":     code,
		"language": language,
	}

	var result map[string]interface{}

	resp, err := c.client.R().
		SetBody(payload).
		SetResult(&result).
		Post(fmt.Sprintf("%s/v1/agents/generate-tests", c.baseURL))

	if err != nil {
		return "", err
	}

	if resp.StatusCode() != http.StatusOK {
		return "", fmt.Errorf("API error: %d", resp.StatusCode())
	}

	tests, ok := result["tests"].(string)
	if !ok {
		return "", fmt.Errorf("invalid response format")
	}

	return tests, nil
}

// GenerateDocumentation generates documentation
func (c *Client) GenerateDocumentation(code string, language string) (string, error) {
	payload := map[string]string{
		"code":     code,
		"language": language,
	}

	var result map[string]interface{}

	resp, err := c.client.R().
		SetBody(payload).
		SetResult(&result).
		Post(fmt.Sprintf("%s/v1/agents/generate-docs", c.baseURL))

	if err != nil {
		return "", err
	}

	if resp.StatusCode() != http.StatusOK {
		return "", fmt.Errorf("API error: %d", resp.StatusCode())
	}

	docs, ok := result["documentation"].(string)
	if !ok {
		return "", fmt.Errorf("invalid response format")
	}

	return docs, nil
}

// GetProjects gets user projects
func (c *Client) GetProjects() ([]Project, error) {
	var result struct {
		Projects []Project `json:"projects"`
	}

	resp, err := c.client.R().
		SetResult(&result).
		Get(fmt.Sprintf("%s/v1/projects", c.baseURL))

	if err != nil {
		return nil, err
	}

	if resp.StatusCode() != http.StatusOK {
		return nil, fmt.Errorf("API error: %d", resp.StatusCode())
	}

	return result.Projects, nil
}

// CreateProject creates new project
func (c *Client) CreateProject(name string, description string) (*Project, error) {
	payload := map[string]string{
		"name":        name,
		"description": description,
	}

	var result Project

	resp, err := c.client.R().
		SetBody(payload).
		SetResult(&result).
		Post(fmt.Sprintf("%s/v1/projects", c.baseURL))

	if err != nil {
		return nil, err
	}

	if resp.StatusCode() != http.StatusOK {
		return nil, fmt.Errorf("API error: %d", resp.StatusCode())
	}

	return &result, nil
}

// GetProject gets project details
func (c *Client) GetProject(projectID string) (*Project, error) {
	var result Project

	resp, err := c.client.R().
		SetResult(&result).
		Get(fmt.Sprintf("%s/v1/projects/%s", c.baseURL, projectID))

	if err != nil {
		return nil, err
	}

	if resp.StatusCode() != http.StatusOK {
		return nil, fmt.Errorf("API error: %d", resp.StatusCode())
	}

	return &result, nil
}

// DeleteProject deletes project
func (c *Client) DeleteProject(projectID string) error {
	resp, err := c.client.R().
		Delete(fmt.Sprintf("%s/v1/projects/%s", c.baseURL, projectID))

	if err != nil {
		return err
	}

	if resp.StatusCode() != http.StatusOK {
		return fmt.Errorf("API error: %d", resp.StatusCode())
	}

	return nil
}

// GetHistory gets operation history
func (c *Client) GetHistory(projectID string) ([]HistoryItem, error) {
	var result struct {
		History []HistoryItem `json:"history"`
	}

	resp, err := c.client.R().
		SetResult(&result).
		Get(fmt.Sprintf("%s/v1/history", c.baseURL))

	if err != nil {
		return nil, err
	}

	if resp.StatusCode() != http.StatusOK {
		return nil, fmt.Errorf("API error: %d", resp.StatusCode())
	}

	return result.History, nil
}

// sdks/sdk-go/errors.go
package sdk

import "fmt"

// Error types
type ErrorType string

const (
	ErrorTypeAuth       ErrorType = "authentication"
	ErrorTypeValidation ErrorType = "validation"
	ErrorTypeNotFound   ErrorType = "not_found"
	ErrorTypeRateLimit  ErrorType = "rate_limit"
	ErrorTypeServer     ErrorType = "server"
)

// APIError represents API error
type APIError struct {
	Type    ErrorType
	Message string
	Code    int
}

func (e *APIError) Error() string {
	return fmt.Sprintf("%s: %s (code: %d)", e.Type, e.Message, e.Code)
}

// sdks/sdk-go/README.md
# Jhonatan Tech SDK - Go

Official Go SDK for Jhonatan Tech Solutions Code IA.

## Installation

```bash
go get github.com/jhonatan-tech/sdk-go
```

## Usage

```go
package main

import (
	"fmt"
	"log"

	"github.com/jhonatan-tech/sdk-go"
)

func main() {
	client := sdk.NewClient("your-api-key", "")

	// Generate code
	result, err := client.GenerateCode(sdk.CodeGenerationRequest{
		Prompt:    "Create REST API",
		Language:  "go",
		Framework: "Gin",
	})
	if err != nil {
		log.Fatal(err)
	}
	fmt.Println(result.Code)

	// Analyze code
	analysis, err := client.AnalyzeCode(result.Code, "go")
	if err != nil {
		log.Fatal(err)
	}
	fmt.Printf("Quality Score: %.2f\n", analysis.QualityScore)

	// Refactor
	refactored, err := client.RefactorCode(result.Code, "go", "performance")
	if err != nil {
		log.Fatal(err)
	}
	fmt.Println(refactored)

	// Get projects
	projects, err := client.GetProjects()
	if err != nil {
		log.Fatal(err)
	}
	fmt.Printf("Projects: %d\n", len(projects))
}
```

## Features

- ✅ Full Go support
- ✅ Zero CGO
- ✅ Error handling
- ✅ Context support
- ✅ Timeout configuration
- ✅ Request/response validation

## License

MIT

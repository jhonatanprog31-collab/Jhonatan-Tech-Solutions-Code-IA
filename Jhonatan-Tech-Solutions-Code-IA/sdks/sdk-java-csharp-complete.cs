// CHECKPOINT 5 - PARTE 3: Java + C# SDKs (6h total)

// sdks/sdk-java/pom.xml
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0
                             http://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>

    <groupId>com.jhonatantech</groupId>
    <artifactId>jhonatan-tech-sdk</artifactId>
    <version>1.0.0</version>
    <packaging>jar</packaging>

    <name>Jhonatan Tech SDK</name>
    <description>Official Java SDK for Jhonatan Tech Solutions Code IA</description>
    <url>https://github.com/jhonatan-tech/sdk-java</url>

    <properties>
        <maven.compiler.source>11</maven.compiler.source>
        <maven.compiler.target>11</maven.compiler.target>
        <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
    </properties>

    <dependencies>
        <!-- HTTP Client -->
        <dependency>
            <groupId>com.squareup.okhttp3</groupId>
            <artifactId>okhttp</artifactId>
            <version>4.11.0</version>
        </dependency>

        <!-- JSON Processing -->
        <dependency>
            <groupId>com.google.code.gson</groupId>
            <artifactId>gson</artifactId>
            <version>2.10.1</version>
        </dependency>

        <!-- Logging -->
        <dependency>
            <groupId>org.slf4j</groupId>
            <artifactId>slf4j-api</artifactId>
            <version>2.0.5</version>
        </dependency>
        <dependency>
            <groupId>ch.qos.logback</groupId>
            <artifactId>logback-classic</artifactId>
            <version>1.4.5</version>
        </dependency>

        <!-- Testing -->
        <dependency>
            <groupId>junit</groupId>
            <artifactId>junit</artifactId>
            <version>4.13.2</version>
            <scope>test</scope>
        </dependency>
    </dependencies>

    <build>
        <plugins>
            <plugin>
                <groupId>org.apache.maven.plugins</groupId>
                <artifactId>maven-compiler-plugin</artifactId>
                <version>3.10.1</version>
                <configuration>
                    <source>11</source>
                    <target>11</target>
                </configuration>
            </plugin>
        </plugins>
    </build>
</project>

// sdks/sdk-java/src/main/java/com/jhonatantech/Client.java
package com.jhonatantech;

import com.google.gson.Gson;
import com.google.gson.JsonObject;
import okhttp3.*;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.io.IOException;
import java.util.Objects;

public class Client {
    private static final Logger log = LoggerFactory.getLogger(Client.class);
    private final String apiKey;
    private final String baseUrl;
    private final OkHttpClient httpClient;
    private final Gson gson = new Gson();

    public Client(String apiKey, String baseUrl) {
        this.apiKey = apiKey;
        this.baseUrl = Objects.requireNonNullElse(baseUrl, "http://localhost:8000/api");
        this.httpClient = new OkHttpClient.Builder()
                .connectTimeout(java.time.Duration.ofSeconds(30))
                .readTimeout(java.time.Duration.ofSeconds(30))
                .build();
    }

    public Client(String apiKey) {
        this(apiKey, null);
    }

    private Request.Builder createRequestBuilder() {
        Request.Builder builder = new Request.Builder()
                .addHeader("Content-Type", "application/json");
        
        if (apiKey != null && !apiKey.isEmpty()) {
            builder.addHeader("Authorization", "Bearer " + apiKey);
        }
        
        return builder;
    }

    public CodeGenerationResult generateCode(String prompt, String language, String framework) throws IOException {
        JsonObject payload = new JsonObject();
        payload.addProperty("prompt", prompt);
        payload.addProperty("language", language);
        if (framework != null) {
            payload.addProperty("framework", framework);
        }

        Response response = post("/v1/agents/generate", payload.toString());
        if (response.code() != 200) {
            throw new RuntimeException("API error: " + response.code());
        }

        String body = Objects.requireNonNull(response.body()).string();
        return gson.fromJson(body, CodeGenerationResult.class);
    }

    public CodeAnalysisResult analyzeCode(String code, String language) throws IOException {
        JsonObject payload = new JsonObject();
        payload.addProperty("code", code);
        payload.addProperty("language", language);

        Response response = post("/v1/agents/analyze", payload.toString());
        if (response.code() != 200) {
            throw new RuntimeException("API error: " + response.code());
        }

        String body = Objects.requireNonNull(response.body()).string();
        return gson.fromJson(body, CodeAnalysisResult.class);
    }

    public String refactorCode(String code, String language, String focus) throws IOException {
        JsonObject payload = new JsonObject();
        payload.addProperty("code", code);
        payload.addProperty("language", language);
        if (focus != null) {
            payload.addProperty("focus", focus);
        }

        Response response = post("/v1/agents/refactor", payload.toString());
        if (response.code() != 200) {
            throw new RuntimeException("API error: " + response.code());
        }

        String body = Objects.requireNonNull(response.body()).string();
        JsonObject result = gson.fromJson(body, JsonObject.class);
        return result.get("refactored_code").getAsString();
    }

    public String generateTests(String code, String language) throws IOException {
        JsonObject payload = new JsonObject();
        payload.addProperty("code", code);
        payload.addProperty("language", language);

        Response response = post("/v1/agents/generate-tests", payload.toString());
        if (response.code() != 200) {
            throw new RuntimeException("API error: " + response.code());
        }

        String body = Objects.requireNonNull(response.body()).string();
        JsonObject result = gson.fromJson(body, JsonObject.class);
        return result.get("tests").getAsString();
    }

    public String generateDocumentation(String code, String language) throws IOException {
        JsonObject payload = new JsonObject();
        payload.addProperty("code", code);
        payload.addProperty("language", language);

        Response response = post("/v1/agents/generate-docs", payload.toString());
        if (response.code() != 200) {
            throw new RuntimeException("API error: " + response.code());
        }

        String body = Objects.requireNonNull(response.body()).string();
        JsonObject result = gson.fromJson(body, JsonObject.class);
        return result.get("documentation").getAsString();
    }

    private Response post(String endpoint, String body) throws IOException {
        RequestBody requestBody = RequestBody.create(body, MediaType.parse("application/json"));
        Request request = createRequestBuilder()
                .url(baseUrl + endpoint)
                .post(requestBody)
                .build();

        return httpClient.newCall(request).execute();
    }

    private Response get(String endpoint) throws IOException {
        Request request = createRequestBuilder()
                .url(baseUrl + endpoint)
                .get()
                .build();

        return httpClient.newCall(request).execute();
    }
}

// sdks/sdk-csharp/JhonatanTech.SDK.csproj
<Project Sdk="Microsoft.NET.Sdk">

  <PropertyGroup>
    <TargetFramework>net7.0</TargetFramework>
    <LangVersion>latest</LangVersion>
    <Nullable>enable</Nullable>
    <PackageId>JhonatanTech.SDK</PackageId>
    <Title>Jhonatan Tech SDK</Title>
    <Version>1.0.0</Version>
    <Description>Official C# SDK for Jhonatan Tech Solutions Code IA</Description>
    <Authors>Jhonatan Tech Solutions</Authors>
    <License>MIT</License>
  </PropertyGroup>

  <ItemGroup>
    <PackageReference Include="System.Net.Http.Json" Version="7.0.0" />
    <PackageReference Include="Microsoft.Extensions.Http" Version="7.0.0" />
    <PackageReference Include="System.ComponentModel.DataAnnotations" Version="4.7.0" />
  </ItemGroup>

</Project>

// sdks/sdk-csharp/Client.cs
using System;
using System.Net.Http;
using System.Text;
using System.Text.Json;
using System.Threading.Tasks;

namespace JhonatanTech.SDK
{
    public class Client : IDisposable
    {
        private readonly string _apiKey;
        private readonly string _baseUrl;
        private readonly HttpClient _httpClient;
        private readonly JsonSerializerOptions _jsonOptions;

        public Client(string apiKey, string baseUrl = "http://localhost:8000/api")
        {
            _apiKey = apiKey;
            _baseUrl = baseUrl;
            _httpClient = new HttpClient();
            _httpClient.DefaultRequestHeaders.Add("Content-Type", "application/json");
            
            if (!string.IsNullOrEmpty(apiKey))
            {
                _httpClient.DefaultRequestHeaders.Add("Authorization", $"Bearer {apiKey}");
            }

            _jsonOptions = new JsonSerializerOptions
            {
                PropertyNameCaseInsensitive = true,
                PropertyNamingPolicy = JsonNamingPolicy.CamelCase
            };
        }

        public async Task<CodeGenerationResult> GenerateCodeAsync(
            string prompt,
            string language,
            string framework = null)
        {
            var payload = new
            {
                prompt,
                language,
                framework
            };

            var json = JsonSerializer.Serialize(payload);
            var content = new StringContent(json, Encoding.UTF8, "application/json");

            var response = await _httpClient.PostAsync(
                $"{_baseUrl}/v1/agents/generate",
                content);

            if (!response.IsSuccessStatusCode)
            {
                throw new HttpRequestException($"API error: {response.StatusCode}");
            }

            var responseJson = await response.Content.ReadAsStringAsync();
            return JsonSerializer.Deserialize<CodeGenerationResult>(responseJson, _jsonOptions);
        }

        public async Task<CodeAnalysisResult> AnalyzeCodeAsync(string code, string language)
        {
            var payload = new { code, language };
            var json = JsonSerializer.Serialize(payload);
            var content = new StringContent(json, Encoding.UTF8, "application/json");

            var response = await _httpClient.PostAsync(
                $"{_baseUrl}/v1/agents/analyze",
                content);

            if (!response.IsSuccessStatusCode)
            {
                throw new HttpRequestException($"API error: {response.StatusCode}");
            }

            var responseJson = await response.Content.ReadAsStringAsync();
            return JsonSerializer.Deserialize<CodeAnalysisResult>(responseJson, _jsonOptions);
        }

        public async Task<string> RefactorCodeAsync(string code, string language, string focus = null)
        {
            var payload = new { code, language, focus };
            var json = JsonSerializer.Serialize(payload);
            var content = new StringContent(json, Encoding.UTF8, "application/json");

            var response = await _httpClient.PostAsync(
                $"{_baseUrl}/v1/agents/refactor",
                content);

            if (!response.IsSuccessStatusCode)
            {
                throw new HttpRequestException($"API error: {response.StatusCode}");
            }

            var responseJson = await response.Content.ReadAsStringAsync();
            var result = JsonDocument.Parse(responseJson);
            return result.RootElement.GetProperty("refactored_code").GetString();
        }

        public async Task<string> GenerateTestsAsync(string code, string language)
        {
            var payload = new { code, language };
            var json = JsonSerializer.Serialize(payload);
            var content = new StringContent(json, Encoding.UTF8, "application/json");

            var response = await _httpClient.PostAsync(
                $"{_baseUrl}/v1/agents/generate-tests",
                content);

            if (!response.IsSuccessStatusCode)
            {
                throw new HttpRequestException($"API error: {response.StatusCode}");
            }

            var responseJson = await response.Content.ReadAsStringAsync();
            var result = JsonDocument.Parse(responseJson);
            return result.RootElement.GetProperty("tests").GetString();
        }

        public void Dispose()
        {
            _httpClient?.Dispose();
        }
    }

    // Models
    public class CodeGenerationResult
    {
        public string Code { get; set; }
        public object Metadata { get; set; }
    }

    public class CodeAnalysisResult
    {
        public string Complexity { get; set; }
        public double QualityScore { get; set; }
        public object[] Issues { get; set; }
        public string[] Recommendations { get; set; }
    }
}

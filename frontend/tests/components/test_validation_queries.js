/**
 * Validation queries for RAG Chatbot
 * Example queries for testing the system
 */

// List of example validation queries for testing the RAG Chatbot system
const validationQueries = {
  basic: [
    {
      query: "What is this documentation about?",
      expectedResponsePattern: "documentation|guide|manual|help",
      description: "Basic welcome query to verify system responds"
    },
    {
      query: "Hello",
      expectedResponsePattern: "Hello|Hi|Greetings|Welcome",
      description: "Greeting response test"
    },
    {
      query: "How do I get started?",
      expectedResponsePattern: "start|begin|setup|install|configure",
      description: "Getting started query"
    }
  ],
  contextAware: [
    {
      query: "Explain the current topic",
      context: {
        url: "https://example.com/documentation/getting-started",
        title: "Getting Started Guide",
        contentPreview: "This guide will help you get started with our system..."
      },
      expectedResponsePattern: "guide|help|started|system|documentation",
      description: "Context-aware query about current page"
    },
    {
      query: "What are the key features?",
      context: {
        url: "https://example.com/features/overview",
        title: "Feature Overview",
        contentPreview: "Our system includes many useful features..."
      },
      expectedResponsePattern: "feature|system|include|useful|many",
      description: "Feature-specific query with context"
    }
  ],
  edgeCases: [
    {
      query: "",
      expectedResponsePattern: "empty|cannot|try|rephrase",
      description: "Empty query handling"
    },
    {
      query: "A".repeat(2001), // Exceeds max length
      expectedResponsePattern: "exceed|limit|shorter|reduce",
      description: "Too long query handling"
    },
    {
      query: "???",
      expectedResponsePattern: "unclear|rephrase|specific|question",
      description: "Unclear query handling"
    },
    {
      query: "This is a normal query",
      expectedResponsePattern: ".+", // Should have some response
      description: "Normal query to ensure system works"
    }
  ],
  errorScenarios: [
    {
      query: "Query that might cause errors",
      simulateApiFailure: true,
      expectedResponsePattern: "error|issue|problem|try again",
      description: "API error handling"
    }
  ]
};

// Function to run validation queries
function runValidationTests(apiClient, validationQueries) {
  console.log("Running validation tests...");

  for (const [category, queries] of Object.entries(validationQueries)) {
    console.log(`\nTesting ${category} queries...`);

    for (const queryObj of queries) {
      console.log(`Testing: ${queryObj.description}`);
      console.log(`Query: "${queryObj.query}"`);

      // Skip API failure simulation in basic validation
      if (queryObj.simulateApiFailure) {
        console.log("Simulated API failure test - skipping execution");
        continue;
      }

      // In a real test, you would call the API:
      // const response = await apiClient.query({
      //   query: queryObj.query,
      //   context: queryObj.context
      // });
      //
      // Then validate response matches expected pattern
      // const matches = new RegExp(queryObj.expectedResponsePattern, 'i').test(response.response);
      // console.log(`Response matches expected pattern: ${matches}`);
    }
  }
}

// Export validation queries for use in tests
module.exports = {
  validationQueries,
  runValidationTests
};

// Example usage:
// const { validationQueries, runValidationTests } = require('./test_validation_queries');
// runValidationTests(mockApiClient, validationQueries);
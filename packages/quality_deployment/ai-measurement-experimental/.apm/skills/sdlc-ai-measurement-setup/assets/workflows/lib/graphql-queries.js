// =============================================================================
// GRAPHQL QUERIES
// =============================================================================

export const PR_DETAILS_QUERY = `
  query($owner: String!, $repo: String!, $prNumber: Int!) {
    repository(owner: $owner, name: $repo) {
      pullRequest(number: $prNumber) {
        title
        body
        closingIssuesReferences(first: 20) {
          nodes {
            number
            title
          }
        }
        timelineItems(first: 100, itemTypes: [CONNECTED_EVENT]) {
          nodes {
            __typename
            ... on ConnectedEvent {
              id
              subject {
                ... on Issue {
                  number
                  title
                }
              }
            }
          }
        }
      }
    }
  }
`;

export const PROJECT_FIELDS_QUERY = `
  query($owner: String!, $repo: String!, $issueNumber: Int!) {
    repository(owner: $owner, name: $repo) {
      issue(number: $issueNumber) {
        projectItems(first: 10) {
          nodes {
            project {
              title
            }
            fieldValues(first: 20) {
              nodes {
                ... on ProjectV2ItemFieldSingleSelectValue {
                  name
                  field {
                    ... on ProjectV2SingleSelectField {
                      name
                    }
                  }
                }
                ... on ProjectV2ItemFieldNumberValue {
                  number
                  field {
                    ... on ProjectV2Field {
                      name
                    }
                  }
                }
                ... on ProjectV2ItemFieldTextValue {
                  text
                  field {
                    ... on ProjectV2Field {
                      name
                    }
                  }
                }
              }
            }
          }
        }
      }
    }
  }
`;

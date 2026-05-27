# Requirements Document

## Introduction

GovTask AI (Forest Division Edition) is a digital governance platform that enables a Divisional Forest Officer (DFO) to create, assign, and track official tasks for forest field staff using voice or text input. The system transcribes voice commands, detects language (Hindi/English), uses AI to extract structured task data, formats tasks as government-standard letters (वन विभाग, छत्तीसगढ़ शासन), notifies assigned employees via SMS and WhatsApp, and collects proof-based status updates from the field.

This document defines the functional and non-functional requirements for the Minimum Viable Product (MVP) covering authentication, role-based task management, voice and text task creation, AI letter formatting, multilingual notifications, proof uploads, employee management, dashboards, PDF generation, AI daily summaries, reports, and multilingual UI.

## Glossary

- **GovTask_System**: The overall GovTask AI platform, comprising frontend (React) and backend (FastAPI) components.
- **Auth_Service**: The authentication subsystem that integrates Firebase Authentication and issues internal JWTs.
- **Task_Service**: The backend subsystem responsible for task creation, assignment, retrieval, status updates, and cancellation.
- **Voice_Service**: The subsystem responsible for receiving recorded audio, transcribing it via Whisper, and routing the transcript for AI extraction.
- **AI_Formatter**: The subsystem that uses GPT-4o to extract structured task fields from text and produce a government-format letter.
- **Letter_Generator**: The subsystem that renders task data into a Hindi/English government-format letter (HTML and PDF).
- **PDF_Generator**: The subsystem that converts a formatted letter into a PDF using WeasyPrint or ReportLab.
- **Notification_Service**: The subsystem that dispatches SMS and WhatsApp messages via Twilio and records delivery status.
- **Storage_Service**: The subsystem that uploads and serves proof files via Firebase Storage.
- **Report_Service**: The subsystem that generates AI daily summaries, employee performance statistics, and exportable task reports.
- **Dashboard**: The frontend dashboard surface; specialized as DFO_Dashboard and Employee_Dashboard.
- **DFO**: Divisional Forest Officer; the sole task creator within a division.
- **Employee**: A non-DFO field staff user (Range Officer, Deputy Range Officer, Beat Officer, Forest Guard, or Clerk) within a division.
- **Super_Admin**: A platform-level administrator with full system access.
- **Division**: An administrative forest division identified by a division code (e.g., KWD).
- **Task**: A unit of work created by a DFO and assigned to one Employee, identified by a Task_ID.
- **Task_ID**: A unique task identifier with the format `FD-{DIVISION_CODE}-{YEAR}-{5-digit-counter}` (e.g., `FD-KWD-2026-00124`).
- **Proof**: A file (image, video, audio, or PDF) uploaded by an assigned Employee as evidence of task progress or completion.
- **JWT**: A signed JSON Web Token issued by the Auth_Service containing `user_id`, `role`, and `division_id` claims.
- **Firebase_Token**: A Firebase-issued ID token presented by clients for verification.
- **Twilio**: The third-party SMS and WhatsApp messaging provider.
- **Whisper**: The OpenAI speech-to-text transcription service.
- **GPT-4o**: The OpenAI large language model used for letter formatting and field extraction.
- **Preferred_Language**: The user's chosen UI language; one of `hi` (Hindi) or `en` (English).
- **Daily_Summary**: An AI-generated Hindi briefing summarizing the day's task activity for a DFO.

## Requirements

### Requirement 1: Phone OTP Authentication for Field Staff

**User Story:** As an Employee with no email account, I want to log in using my phone number and a one-time password, so that I can access my assigned tasks from a mobile device.

#### Acceptance Criteria

1. WHEN an Employee submits a phone number in E.164 format (maximum 15 digits, leading "+" and country code) to the login form, THE Auth_Service SHALL request Firebase to send a 6-digit numeric OTP to that phone number within 5 seconds.
2. IF the submitted phone number is not in valid E.164 format, THEN THE Auth_Service SHALL reject the request with an error indicating invalid phone number format and SHALL NOT request an OTP from Firebase.
3. IF the submitted phone number is not registered as an active user, THEN THE Auth_Service SHALL reject the login attempt with an error indicating the user is not registered and SHALL NOT request an OTP from Firebase.
4. WHEN an Employee submits a 6-digit OTP within 5 minutes (300 seconds) of OTP issuance, THE Auth_Service SHALL verify the Firebase_Token and issue an internal JWT containing `user_id`, `role`, and `division_id`.
5. IF an Employee submits an OTP that does not match the issued OTP, or submits an OTP after 5 minutes from issuance, THEN THE Auth_Service SHALL return an authentication error indicating invalid or expired OTP and SHALL NOT issue a JWT.
6. IF an Employee submits 5 consecutive invalid OTPs for the same phone number within a 15-minute window, THEN THE Auth_Service SHALL block further OTP verification attempts for that phone number for 30 minutes and SHALL return an error indicating the account is temporarily locked.
7. WHEN authentication succeeds, THE Auth_Service SHALL issue a refresh token with a validity of 7 days (604,800 seconds) from the time of issuance.
8. THE Auth_Service SHALL set the issued JWT validity to 8 hours (28,800 seconds) from the time of issuance.

### Requirement 2: Email and Password Authentication for DFO and Admin

**User Story:** As a DFO or Super_Admin, I want to log in using my email and password, so that I can access administrative features from a desktop browser.

#### Acceptance Criteria

1. WHEN a DFO or Super_Admin submits an email and password via the desktop browser login interface, THE Auth_Service SHALL validate that the email is syntactically well-formed (maximum 254 characters) and the password is between 8 and 128 characters, and SHALL forward valid credentials to Firebase Authentication for verification within 5 seconds.
2. WHEN Firebase Authentication confirms the submitted credentials are valid, THE Auth_Service SHALL issue an internal JWT containing `user_id`, `role`, and `division_id` with an expiration of 8 hours from the time of issuance.
3. IF the submitted credentials fail Firebase Authentication verification, THEN THE Auth_Service SHALL return an error response indicating invalid credentials within 2 seconds and SHALL NOT issue a JWT.
4. WHERE Google OAuth is enabled for a DFO account, WHEN that DFO initiates login through the Google OAuth flow, THE Auth_Service SHALL accept the Google OAuth credentials as an alternative authentication method and SHALL issue an internal JWT with the same structure (`user_id`, `role`, `division_id`) and 8-hour expiration as the email/password flow.
5. IF an account with the Employee role attempts to log in via the email and password endpoint, THEN THE Auth_Service SHALL reject the request with an error indicating that the login method is not permitted for the Employee role and SHALL NOT issue a JWT.
6. IF the same email address fails authentication 5 consecutive times within a 15-minute window, THEN THE Auth_Service SHALL temporarily lock the account for 15 minutes, SHALL reject further login attempts during the lockout window with an error indicating the account is temporarily locked, and SHALL NOT issue a JWT.
7. IF Firebase Authentication is unreachable or does not respond within 5 seconds, THEN THE Auth_Service SHALL return an error indicating the authentication service is unavailable and SHALL NOT issue a JWT.

### Requirement 3: JWT Verification and Session Expiry

**User Story:** As any authenticated user, I want my session to remain secure and to be informed when it expires, so that I am not silently locked out or left with stale access.

#### Acceptance Criteria

1. WHEN a request is made to any authenticated endpoint, THE Auth_Service SHALL, within 500 milliseconds, verify that the presented JWT has a valid signature, has not expired (allowing no more than 30 seconds of clock skew), and contains non-empty values for the required claims `user_id`, `role`, and `division_id`.
2. IF the JWT is missing, malformed, or has an invalid signature, THEN THE Auth_Service SHALL reject the request with HTTP status 401 and an error code indicating "invalid token", without processing the request payload.
3. IF the JWT is well-formed and signed but is missing any of the required claims (`user_id`, `role`, `division_id`) or contains empty values for them, THEN THE Auth_Service SHALL reject the request with HTTP status 401 and an error code indicating "invalid claims".
4. IF the JWT has expired beyond the 30-second clock skew tolerance, THEN THE Auth_Service SHALL reject the request with HTTP status 401 and an error code indicating "expired token".
5. WHEN the frontend receives an "expired token" error, THE GovTask_System SHALL, within 2 seconds, clear all client-side session data, display a session-expired toast in the user's Preferred_Language for at least 5 seconds, and redirect the browser to the login screen.
6. WHEN a valid, non-revoked refresh token is presented before its 7-day expiry, THE Auth_Service SHALL issue a new JWT with an 8-hour validity within 1 second of receiving the refresh request.
7. IF a presented refresh token is expired, revoked, malformed, or unrecognized, THEN THE Auth_Service SHALL reject the refresh request with HTTP status 401 and an error code indicating "invalid refresh token", and SHALL NOT issue a new JWT.

### Requirement 4: Role-Based Authorization

**User Story:** As the GovTask_System, I want to enforce role-based permissions on every protected operation, so that users can only perform actions allowed by their role.

#### Acceptance Criteria

1. WHEN an authenticated Super_Admin or DFO submits a task creation request with all required fields populated, THE Task_Service SHALL accept the request, proceed with task creation, and complete the authorization decision within 2 seconds.
2. IF an authenticated Employee submits a task creation request, THEN THE Task_Service SHALL reject the request with a permission-denied error indicating insufficient role privileges and SHALL NOT create any task record.
3. WHEN an authenticated Super_Admin or DFO requests the list of tasks for a division, THE Task_Service SHALL return tasks scoped to the requester's authorized divisions, where Super_Admin is authorized for all divisions and DFO is authorized only for the DFO's assigned division.
4. WHEN an authenticated Employee requests the task list, THE Task_Service SHALL return only tasks where the assigned `user_id` matches that Employee's `user_id`, including tasks in any status, and SHALL exclude all other tasks from the response.
5. IF an authenticated Employee requests details of a task whose assigned `user_id` does not match that Employee's `user_id`, THEN THE Task_Service SHALL reject the request with a permission-denied error and SHALL NOT return any task content or metadata.
6. WHEN an authenticated Super_Admin or DFO submits an employee management request to create, edit, or deactivate an employee within the requester's authorized division scope (all divisions for Super_Admin, assigned division only for DFO), THE Task_Service SHALL accept the request.
7. IF an authenticated Employee submits an employee management request to create, edit, or deactivate an employee, THEN THE Task_Service SHALL reject the request with a permission-denied error and SHALL NOT modify any employee record.
8. WHEN an authenticated Employee submits a proof upload for a task whose assigned `user_id` matches that Employee's `user_id`, THE Storage_Service SHALL accept the upload.
9. IF an authenticated DFO or Super_Admin submits a proof upload, THEN THE Storage_Service SHALL reject the request with a permission-denied error and SHALL NOT store the uploaded content.
10. WHEN an authenticated DFO or Super_Admin submits a report generation request, THE Report_Service SHALL accept the request.
11. IF an authenticated Employee submits a report generation request, THEN THE Report_Service SHALL reject the request with a permission-denied error and SHALL NOT initiate report generation.
12. IF a request to the Task_Service, Storage_Service, or Report_Service arrives without an authentication token or with an expired or invalid token, THEN the receiving service SHALL reject the request with an authentication-required error before evaluating any role-based permission and SHALL NOT perform the requested operation.
13. IF a DFO submits any request (task access, task list, task detail, or employee management) targeting a resource that does not belong to the DFO's assigned division, THEN THE Task_Service SHALL reject the request with a permission-denied error and SHALL NOT return or modify the targeted resource.
14. IF an authenticated Employee submits a proof upload for a task whose assigned `user_id` does not match that Employee's `user_id`, THEN THE Storage_Service SHALL reject the request with a permission-denied error and SHALL NOT store the uploaded content.

### Requirement 5: Employee Management by DFO

**User Story:** As a DFO, I want to add, edit, and deactivate employees in my division, so that I can keep the assignable workforce list accurate.

#### Acceptance Criteria

1. WHEN a DFO submits a new employee record containing non-empty `name` (1-100 characters), `designation` (1-100 characters), `phone` (10-15 digits), `role`, `division`, and `preferred_language`, THE Task_Service SHALL create an employee record with `is_active` set to true and `division` set to the submitting DFO's division.
2. IF a DFO submits a new employee record missing any of the required fields (`name`, `designation`, `phone`, `role`, `division`, `preferred_language`) or with a field that violates its length or format constraint, THEN THE Task_Service SHALL reject the request with a validation error identifying the failing field and SHALL NOT create any employee record.
3. IF a DFO submits a new employee whose `phone` matches the `phone` of any existing user with `is_active` set to true, THEN THE Task_Service SHALL reject the request with a "duplicate phone" error and SHALL NOT create any employee record.
4. WHEN a DFO edits an existing employee in the DFO's division by submitting updates to one or more of `name`, `designation`, `phone`, `role`, or `preferred_language`, THE Task_Service SHALL validate the submitted fields against the same length and format constraints as creation and persist only the submitted fields, leaving all other fields unchanged.
5. IF a DFO attempts to edit or deactivate an employee whose `division` does not match the DFO's `division`, THEN THE Task_Service SHALL reject the request with an authorization error indicating the employee is outside the DFO's division and SHALL NOT modify the employee record.
6. WHEN a DFO deactivates an employee in the DFO's division, THE Task_Service SHALL set `is_active` to false on that employee record and SHALL return a confirmation response indicating the employee is deactivated.
7. WHILE an employee has `is_active` set to false, THE Task_Service SHALL exclude that employee from the results of any assignment candidate query.
8. WHILE an employee has `is_active` set to false, THE Auth_Service SHALL reject login attempts from that employee with an "account deactivated" error and SHALL NOT issue a session for that employee.

### Requirement 6: Text-Based Task Creation and AI Letter Formatting

**User Story:** As a DFO, I want to type a task description and have it formatted into an official government letter, so that the assignment is presentable and standardized.

#### Acceptance Criteria

1. WHEN a DFO submits raw task text between 1 and 5000 characters to the text formatting endpoint, THE AI_Formatter SHALL extract the fields `title`, `description`, `deadline`, `priority`, `assigned_employee_hint`, and `location` within 30 seconds.
2. WHEN field extraction completes and the input language is detected as Hindi or English, THE AI_Formatter SHALL produce a `formatted_letter` of up to 5000 characters in the same detected language.
3. IF any of the required fields `title`, `description`, or `deadline` cannot be extracted from the input, THEN THE AI_Formatter SHALL return each unextracted required field as null and SHALL include a list of the missing required field names in the response.
4. WHEN the DFO confirms a formatted task, THE Task_Service SHALL persist the task with `raw_voice_transcript` empty, `formatted_letter` populated, and `status` set to `pending`.
5. IF the AI_Formatter does not return a response within 30 seconds or returns a processing failure, THEN THE Task_Service SHALL return an error response indicating formatting failure and SHALL NOT persist the task.
6. IF the submitted raw task text is empty or exceeds 5000 characters, THEN THE AI_Formatter SHALL reject the request with an error response indicating invalid input length and SHALL NOT invoke field extraction.
7. IF the input language cannot be classified as Hindi or English, THEN THE AI_Formatter SHALL produce the `formatted_letter` in English and SHALL include a language fallback indicator in the response.

### Requirement 7: Voice-Based Task Creation

**User Story:** As a DFO, I want to record a voice instruction and have the system transcribe and format it into an official task, so that I can create assignments hands-free.

#### Acceptance Criteria

1. WHEN a DFO uploads a recorded audio file in a supported format (mp3, wav, m4a, ogg, or webm) to the voice task creation endpoint, THE Voice_Service SHALL submit the audio to Whisper for transcription and SHALL complete transcription within 60 seconds for audio up to 10 minutes long.
2. IF the uploaded file is not in a supported audio format, THEN THE Voice_Service SHALL reject the request with an error response indicating unsupported format and SHALL NOT invoke transcription.
3. WHEN transcription completes, THE Voice_Service SHALL run language detection on the transcript using `langdetect` and SHALL classify the language as `hi`, `en`, or `unknown`.
4. IF the detected language is `unknown`, THEN THE Voice_Service SHALL default the language to `en` for downstream formatting and SHALL flag the draft with a language-uncertainty indicator visible to the DFO.
5. WHEN the transcript and detected language are available, THE Voice_Service SHALL pass them to the AI_Formatter to extract `title`, `description`, `deadline`, `priority`, `assigned_employee_hint`, `location`, and `formatted_letter`.
6. WHEN the AI_Formatter returns extracted fields, THE Task_Service SHALL return the draft task to the DFO for review and editing without persisting it.
7. WHEN the DFO confirms the reviewed draft, THE Task_Service SHALL persist the task with `raw_voice_transcript` populated and `formatted_letter` populated.
8. IF audio transcription fails or does not complete within 60 seconds, THEN THE Voice_Service SHALL return an error response identifying the transcription stage as the failure point, SHALL NOT persist any task, and SHALL preserve the uploaded audio for retry within the active session.
9. IF the AI_Formatter fails to return the required fields or returns an incomplete result missing any of `title`, `description`, or `deadline`, THEN THE Voice_Service SHALL return an error response identifying the formatting stage as the failure point and SHALL return the raw transcript to the DFO for manual editing.
10. IF the uploaded audio exceeds 25 MB in size or 10 minutes in duration, THEN THE Voice_Service SHALL reject the request with a "file too large" error before invoking transcription.
11. WHILE voice processing is in progress, THE GovTask_System SHALL display a progress indicator to the DFO that updates at least once every 2 seconds and shows the current stage as one of: uploading, transcribing, or formatting.

### Requirement 8: Task Persistence and Identifier Generation

**User Story:** As a DFO, I want every task to have a unique, traceable identifier in a standard government format, so that I can reference tasks in official correspondence.

#### Acceptance Criteria

1. WHEN a new task is persisted, THE Task_Service SHALL assign a `task_id` matching the format `FD-{DIVISION_CODE}-{YEAR}-{NNNNN}`, where `DIVISION_CODE` is the uppercase 2 to 10 character alphanumeric division code, `YEAR` is the four-digit current calendar year in UTC, and `NNNNN` is a zero-padded 5-digit counter ranging from `00001` to `99999`.
2. THE Task_Service SHALL increment the counter portion of `task_id` monotonically by 1 per division per year, starting at `00001` and resetting to `00001` at the start of each new UTC calendar year for each division.
3. THE Task_Service SHALL ensure every persisted `task_id` is unique across the GovTask_System.
4. WHEN a task is persisted, THE Task_Service SHALL store `assigned_by`, `assigned_to`, `priority`, `deadline`, `department`, `location`, `status`, a creation timestamp, and an update timestamp, with both timestamps recorded in UTC.
5. WHEN a task is created, THE Task_Service SHALL set its initial `status` to `pending`.
6. IF any of the required fields (`assigned_by`, `assigned_to`, `priority`, `deadline`, `department`, `location`) is missing or empty when a task is submitted for persistence, THEN THE Task_Service SHALL reject the persistence request, return an error indicating which required field(s) are missing, and SHALL NOT assign a `task_id` or persist any partial task data.
7. IF the persistence operation fails due to storage unavailability or a `task_id` collision, THEN THE Task_Service SHALL roll back any partial changes, return an error indicating persistence failure within 5 seconds of the request, and SHALL NOT consume the counter value for that division-year.
8. IF the counter for a given division and year reaches `99999`, THEN THE Task_Service SHALL reject further task creation for that division-year combination and return an error indicating that the annual task identifier limit has been reached.

### Requirement 9: Task Status Updates by Employees

**User Story:** As an Employee, I want to update the status of my assigned task with a message and optional voice note, so that the DFO can track progress.

#### Acceptance Criteria

1. WHEN an Employee submits a status update for a task assigned to that Employee with a message of 1 to 1000 non-whitespace characters, THE Task_Service SHALL append a `task_update` record containing `task_id`, `updated_by`, `status_update`, `message`, and `created_at` set to the server's current UTC timestamp in ISO 8601 format.
2. WHERE the Employee includes a voice note in MP3, WAV, or M4A format with size up to 10 MB, THE Storage_Service SHALL upload the voice note and THE Task_Service SHALL store the resulting URL on the `task_update` record.
3. WHEN a status update specifies a transition permitted from the current status (`pending` → `in_progress`; `in_progress` → `completed`, `delayed`, or `cancelled`; `delayed` → `in_progress`, `completed`, or `cancelled`), THE Task_Service SHALL update the task's `status` field to the new value.
4. IF an Employee submits a status transition that is not permitted from the current status as defined in criterion 3, THEN THE Task_Service SHALL reject the request with an error indicating an invalid status transition, preserve the current task status, and not create a `task_update` record.
5. IF an Employee submits a status update for a task not assigned to that Employee, THEN THE Task_Service SHALL reject the request with HTTP status 403 and not create a `task_update` record.
6. IF the submitted message is empty, contains only whitespace, or exceeds 1000 characters, THEN THE Task_Service SHALL reject the request with a validation error indicating the message length constraint and not create a `task_update` record.
7. IF a submitted voice note exceeds 10 MB or is not in MP3, WAV, or M4A format, THEN THE Task_Service SHALL reject the request with a validation error indicating the voice note constraint and not create a `task_update` record.
8. IF the Storage_Service fails to upload the voice note, THEN THE Task_Service SHALL reject the request with an error indicating a voice note upload failure, preserve the current task status, and not create a `task_update` record.

### Requirement 10: Proof Uploads by Employees

**User Story:** As an Employee, I want to upload photos, videos, audio, or PDF documents as proof of task work, so that the DFO has verifiable evidence.

#### Acceptance Criteria

1. WHEN an Employee uploads a proof file with a `caption` of 1 to 500 characters for a task that is currently assigned to that Employee, THE Storage_Service SHALL store the file in Firebase Storage and THE Task_Service SHALL persist a `task_proof` record containing `task_id`, `uploaded_by`, `file_url`, `file_type`, `caption`, and `uploaded_at` within 10 seconds of the upload completing.
2. THE Storage_Service SHALL accept proof uploads only when the declared `file_type` is exactly one of: `image`, `video`, `audio`, or `pdf`.
3. IF an upload exceeds 50 megabytes, THEN THE Storage_Service SHALL reject the upload with a "file size exceeds limit" error, no file SHALL be stored in Firebase Storage, and no `task_proof` record SHALL be created.
4. IF an upload's MIME type does not match the declared `file_type` or the declared `file_type` is not in the allowed set (`image`, `video`, `audio`, `pdf`), THEN THE Storage_Service SHALL reject the upload with a "file type not allowed" error, no file SHALL be stored in Firebase Storage, and no `task_proof` record SHALL be created.
5. IF a non-Employee user attempts to upload a proof, THEN THE Storage_Service SHALL reject the request with HTTP status 403 and no file SHALL be stored.
6. IF an Employee attempts to upload a proof for a task that is not currently assigned to that Employee, THEN THE Task_Service SHALL reject the upload with an authorization error indicating the task is not assigned to the requesting user and no `task_proof` record SHALL be created.
7. IF the Task_Service fails to persist the `task_proof` record after the file has been stored, THEN THE Storage_Service SHALL delete the stored file and return an error indicating the proof upload failed so that no orphaned files remain.

### Requirement 11: Government-Format Letter Generation (Hindi and English)

**User Story:** As a DFO, I want each task formatted as an official Forest Department letter in Hindi or English, so that assignments meet government documentation standards.

#### Acceptance Criteria

1. WHEN the AI_Formatter produces a formatted letter for a task whose language is identified as Hindi, THE Letter_Generator SHALL render the letter using the Hindi government template containing the headings "वन विभाग" and "छत्तीसगढ़ शासन" displayed at the top of the letter.
2. WHEN the AI_Formatter produces a formatted letter for a task whose language is identified as English, THE Letter_Generator SHALL render the letter using the English government template containing the headings "Forest Department" and "Government of Chhattisgarh" displayed at the top of the letter.
3. WHEN rendering a letter, THE Letter_Generator SHALL include all of the following fields with non-empty values: `task_id`, `title`, `description`, `deadline`, `priority`, `assigned_to`, `assigned_by`, `location`, and the issuance date formatted as DD-MM-YYYY.
4. IF the language of the task cannot be determined from the task data, THEN THE Letter_Generator SHALL render the letter using the Hindi government template and SHALL include an indication on the letter that the language was defaulted.
5. IF any of the required fields (`task_id`, `title`, `description`, `deadline`, `priority`, `assigned_to`, `assigned_by`, `location`, issuance date) is missing or empty when rendering is requested, THEN THE Letter_Generator SHALL abort the rendering operation and SHALL return an error indicating which field is missing, without producing a partial letter.
6. WHEN rendering a letter in either language, THE Letter_Generator SHALL display all field labels and static template text in the same language as the selected template, such that a Hindi letter contains no English labels and an English letter contains no Hindi labels except for proper nouns.

### Requirement 12: PDF Generation of Task Letters

**User Story:** As a DFO, I want to download a task as a PDF in the government letter format, so that I can print, sign, and archive it.

#### Acceptance Criteria

1. WHEN a DFO or Super_Admin requests a task PDF for an existing task, THE PDF_Generator SHALL render the task's `formatted_letter` into a PDF document using WeasyPrint or ReportLab on A4 page size and SHALL complete the rendering within 10 seconds for letters up to 5 pages.
2. WHEN generating a task PDF, THE PDF_Generator SHALL include the `task_id`, `title`, `description`, `deadline`, `priority`, `assigned_to`, `assigned_by`, `location`, and issuance date with values identical to those in the rendered HTML letter.
3. IF the language of the task is Hindi, THEN THE PDF_Generator SHALL embed a Devanagari-capable Unicode font such that every Devanagari character present in the `formatted_letter` appears in the PDF without missing-glyph or substitution placeholders.
4. IF PDF rendering fails, THEN THE PDF_Generator SHALL return an error response indicating PDF generation failure and SHALL NOT return a partially rendered or truncated file.
5. IF an Employee requests a task PDF, THEN THE PDF_Generator SHALL reject the request with HTTP status 403 and SHALL NOT initiate PDF generation.

### Requirement 13: SMS and WhatsApp Notifications via Twilio

**User Story:** As an Employee, I want to be notified by SMS and WhatsApp when a task is assigned to me or its deadline is approaching, so that I can act on time without checking the app.

#### Acceptance Criteria

1. WHEN a task is persisted with a non-null `assigned_to` Employee, THE Notification_Service SHALL dispatch an assignment notification via SMS and WhatsApp to that Employee's registered phone number using Twilio within 60 seconds of task persistence.
2. WHEN dispatching a notification to an assignee whose `preferred_language` is `hi`, THE Notification_Service SHALL use the Hindi message template.
3. WHEN dispatching a notification to an assignee whose `preferred_language` is `en`, is missing, or holds any value other than `hi`, THE Notification_Service SHALL use the English message template as the default.
4. WHEN a task's deadline is between 23 hours 55 minutes and 24 hours 5 minutes away and the task `status` is neither `completed` nor `cancelled`, THE Notification_Service SHALL send exactly one deadline reminder via SMS and WhatsApp per task.
5. WHEN a notification dispatch is attempted, THE Notification_Service SHALL persist a `notification` record containing `user_id`, `task_id`, `channel`, `message`, `status` initialized to `pending`, and `sent_at` set to the dispatch timestamp.
6. WHEN Twilio confirms successful delivery within 30 seconds of dispatch, THE Notification_Service SHALL update the `notification.status` to `sent`.
7. IF Twilio reports a delivery failure or no delivery confirmation is received within 30 seconds, THEN THE Notification_Service SHALL set the `notification.status` to `failed` and SHALL retry delivery up to 3 additional times with backoff intervals of 30 seconds, 60 seconds, and 120 seconds between successive attempts.
8. IF a notification has not been delivered after 3 retries, THEN THE Notification_Service SHALL leave the final `notification.status` as `failed` and SHALL surface the failure in the DFO_Dashboard notification log view within 60 seconds of the final retry.
9. IF the assignee has no registered phone number or the registered phone number fails Twilio format validation, THEN THE Notification_Service SHALL set the `notification.status` to `failed`, SHALL skip Twilio dispatch and retries, and SHALL surface the failure in the DFO_Dashboard notification log view with an indication that the phone number is missing or invalid.

### Requirement 14: DFO Dashboard

**User Story:** As a DFO, I want a dashboard showing key statistics, charts, and a prominent voice-create action, so that I can run my division at a glance.

#### Acceptance Criteria

1. WHEN a DFO loads the DFO_Dashboard, THE Dashboard SHALL display stat cards within 3 seconds showing total tasks, pending tasks, in-progress tasks, completed tasks, and delayed tasks (defined as tasks whose due date is earlier than the current date and whose status is not completed) scoped to the DFO's division.
2. WHEN the DFO_Dashboard loads, THE Dashboard SHALL display a weekly performance chart covering the most recent 7 calendar days ending on the current date and a completion donut chart showing the proportion of completed versus non-completed tasks for the DFO's division.
3. WHEN the DFO_Dashboard loads, THE Dashboard SHALL display the most recent Daily_Summary for the DFO's division, or a placeholder indicating that no summary is available when none exists.
4. WHEN the DFO_Dashboard loads, THE Dashboard SHALL display a recent tasks table containing the 10 most recently updated tasks for the DFO's division ordered by last update timestamp descending, or all available tasks when fewer than 10 exist.
5. THE DFO_Dashboard SHALL render a voice-create action that is located in the dashboard's primary action region and visible without scrolling at viewport widths of 1024 pixels or greater.
6. WHEN the DFO activates the voice-create action, THE Dashboard SHALL initiate the voice task creation flow.
7. IF the Dashboard fails to retrieve stat, chart, summary, or recent tasks data, THEN THE Dashboard SHALL display an error indication for the affected section and preserve previously loaded data in the remaining sections.

### Requirement 15: Employee Dashboard

**User Story:** As an Employee using a mobile phone in the field, I want a simple, large-text dashboard listing my tasks with quick actions, so that I can work efficiently without technical friction.

#### Acceptance Criteria

1. WHEN an authenticated Employee loads the Employee_Dashboard, THE Dashboard SHALL display only the tasks whose assignee matches that Employee's identity, ordered first by priority (urgent, then high, then medium, then low) and then by due date ascending, with the initial task list rendered within 3 seconds on a mobile network connection.
2. THE Employee_Dashboard SHALL render each task card with a priority color indicator: green for `low`, yellow for `medium`, orange for `high`, and red for `urgent`.
3. THE Employee_Dashboard SHALL render body text at a minimum font size of 16 pixels and SHALL display all interactive content without horizontal scrolling at viewport widths from 360 pixels up to 1920 pixels.
4. THE Employee_Dashboard SHALL render a "Start Task" action on each task with `status` equal to `pending` and an "Upload Proof" action on each task with `status` equal to `in_progress` or `completed`.
5. WHEN an Employee activates the "Start Task" action on a `pending` task, THE Task_Service SHALL transition the task `status` from `pending` to `in_progress` within 2 seconds, and THE Employee_Dashboard SHALL replace the "Start Task" action with the "Upload Proof" action on that task.
6. IF the Task_Service fails to transition a task `status` following a "Start Task" activation, THEN THE Employee_Dashboard SHALL retain the original `pending` status, display an error message indicating the action failed, and present a retry action.
7. IF the authenticated Employee has zero assigned tasks, THEN THE Employee_Dashboard SHALL display an empty-state message indicating that no tasks are currently assigned.
8. IF the Employee_Dashboard cannot retrieve the assigned task list, THEN it SHALL display an error message indicating tasks could not be loaded and present a retry action.

### Requirement 16: AI Daily Summary

**User Story:** As a DFO, I want a Hindi daily briefing summarizing the day's task activity, so that I can quickly understand division progress.

#### Acceptance Criteria

1. WHEN the scheduled daily summary job runs at 18:00 IST for a division, THE Report_Service SHALL aggregate that day's (00:00:00 to 23:59:59 IST) task creations, completions, delays, and pending counts for that division and SHALL request a Hindi summary from GPT-4o within a 30-second request timeout.
2. WHEN a successful GPT-4o response is received within the 30-second timeout, THE Report_Service SHALL persist the Daily_Summary record associated with the division identifier and the summary date, with the Hindi summary text limited to a maximum of 2000 characters.
3. WHEN a DFO requests the Daily_Summary, THE Report_Service SHALL return the most recent persisted Daily_Summary for the DFO's division within 2 seconds.
4. IF no Daily_Summary exists for the DFO's division, THEN THE Report_Service SHALL return an error response indicating that no summary is available for the requested division and date.
5. IF GPT-4o fails to return a summary within the 30-second timeout, returns an error, or is unreachable after 3 retry attempts, THEN THE Report_Service SHALL persist a fallback Daily_Summary in Hindi containing the raw aggregated counts (creations, completions, delays, pending) and SHALL mark the record with a fallback indicator.

### Requirement 17: Reports and Employee Performance Statistics

**User Story:** As a DFO, I want to view employee performance statistics and export task reports as PDF, so that I can review accountability and share records.

#### Acceptance Criteria

1. WHEN a DFO requests employee performance statistics for the DFO's assigned division with a date range where end_date is on or after start_date and the range spans no more than 365 days, THE Report_Service SHALL return, within 5 seconds, per-employee counts of tasks `assigned`, `completed`, `delayed`, and `pending` scoped to the requested date range, with a zero count shown for any in-division employee having no matching tasks.
2. WHEN a DFO requests a task report PDF with a valid filter (date range up to 365 days, optional status drawn from the defined task status set, optional employee belonging to the DFO's division) that matches at least one task, THE Report_Service SHALL produce, within 10 seconds, a downloadable PDF containing each matching task's `task_id`, `title`, `assigned_to`, `priority`, `deadline`, and `status`, supporting up to 10,000 task entries per report.
3. IF the requested report's filter matches zero tasks, THEN THE Report_Service SHALL return a PDF containing an explicit "no records found" notice rather than an empty document.
4. IF a DFO submits a statistics or report request with an invalid date range (end_date earlier than start_date, range exceeding 365 days, or malformed date values), THEN THE Report_Service SHALL reject the request and return an error response indicating the specific date-range validation failure, without generating a report.
5. IF a DFO requests statistics or a task report referencing an employee or data outside the DFO's assigned division, THEN THE Report_Service SHALL reject the request and return an authorization error indicating insufficient permission, without exposing data from other divisions.
6. IF PDF generation fails for a request whose filter matches one or more tasks, THEN THE Report_Service SHALL return an error response indicating PDF generation failure and SHALL NOT return a partial or corrupted PDF.

### Requirement 18: Multilingual UI (i18n)

**User Story:** As a Hindi-speaking field staff member, I want the user interface in Hindi by default, so that I can use the system without an English barrier.

#### Acceptance Criteria

1. WHEN a user loads the GovTask_System frontend without a stored Preferred_Language, THE GovTask_System SHALL detect the browser's primary language tag and SHALL set the UI language to `hi` if the primary language tag equals `hi` or any `hi-*` regional variant, or to `en` for all other values, completing detection before the first interactive render.
2. WHILE a user has a Preferred_Language with a value of `hi` or `en` stored on the user profile, THE GovTask_System SHALL render the UI in that Preferred_Language and SHALL ignore the browser language for that user.
3. WHEN a user selects a value of `hi` or `en` from the language selector, THE GovTask_System SHALL persist the new value to the user's `preferred_language` field and SHALL re-render all visible UI text in the selected language within 2 seconds without requiring a full page reload.
4. IF persisting the new Preferred_Language to the user profile fails, THEN THE GovTask_System SHALL retain the previously stored Preferred_Language, SHALL display an error message indicating that the language preference could not be saved, and SHALL keep the language selector enabled so the user can retry.
5. THE GovTask_System SHALL provide Hindi and English translations for every user-facing UI string, form label, validation message, error message, and notification template referenced by Requirement 13, such that the count of untranslated keys in either language is zero at release.
6. IF a UI string lacks a translation in the active UI language at runtime, THEN THE GovTask_System SHALL render the English value as a fallback and SHALL not display empty text or raw translation keys to the user.

### Requirement 19: Security Controls

**User Story:** As a Super_Admin, I want strong baseline security controls on the GovTask_System, so that division and citizen-related data are protected from common threats.

#### Acceptance Criteria

1. THE GovTask_System SHALL apply JWT verification middleware to every backend endpoint except the login endpoint, OTP request endpoint, and health-check endpoint.
2. THE Auth_Service SHALL verify Firebase_Tokens server-side using the Firebase Admin SDK before issuing an internal JWT, and SHALL NOT issue an internal JWT for any Firebase_Token that fails verification (invalid signature, expired, revoked, or wrong audience).
3. THE Task_Service SHALL execute a `@require_role` check on every endpoint that mutates tasks, employees, notifications, or reports before the mutation is performed.
4. THE Storage_Service SHALL validate that each uploaded file's MIME type appears in the configured allowed-MIME-types list and that the file size does not exceed the per-file limit defined for its `file_type` (50 MB for proof uploads, 10 MB for voice notes) before persisting any file.
5. THE Task_Service SHALL use parameterized SQL queries via SQLAlchemy ORM for all database operations and SHALL NOT execute database statements built by string concatenation of caller-supplied input.
6. WHEN a single authenticated user exceeds 100 requests within any rolling 60-second window, THE GovTask_System SHALL reject additional requests from that user with HTTP status 429 until the window resets.
7. WHILE the GovTask_System runs in the production environment, THE GovTask_System SHALL accept only HTTPS connections and SHALL redirect HTTP requests to HTTPS.
8. THE GovTask_System SHALL load all secrets (API keys, Firebase credentials, Twilio credentials, database URL, JWT signing key) from environment variables and SHALL NOT commit secrets to source control.
9. THE GovTask_System SHALL accept cross-origin requests only from origins listed in the configured CORS allowlist and SHALL NOT return cross-origin response headers permitting access for requests originating from non-allowlisted origins.
10. IF a request to a JWT-protected endpoint has a missing, malformed, expired, or signature-invalid JWT, THEN THE GovTask_System SHALL reject the request with HTTP status 401 and SHALL NOT execute the endpoint's business logic.
11. IF the `@require_role` check on a Task_Service mutation endpoint fails for the authenticated user, THEN THE Task_Service SHALL reject the request with HTTP status 403 and SHALL NOT modify any persisted data.
12. IF an uploaded file's MIME type is absent from the configured allowed-MIME-types list or its size exceeds the per-file limit defined in criterion 4, THEN THE Storage_Service SHALL reject the upload with HTTP status 400 and SHALL NOT persist any portion of the file.

### Requirement 20: Performance and Responsiveness of Voice Workflow

**User Story:** As a DFO, I want the voice task creation workflow to feel responsive, so that I can trust it during busy field operations.

#### Acceptance Criteria

1. WHILE the voice processing pipeline is running, THE GovTask_System SHALL display a progress indicator on the DFO_Dashboard that identifies the active stage as one of "Transcribing", "Detecting Language", or "Formatting", and SHALL update the indicator within 500 milliseconds of each stage transition.
2. WHEN voice processing completes successfully, THE GovTask_System SHALL display the editable draft task to the DFO within 1 second of receiving the AI_Formatter response.
3. IF the combined voice processing pipeline does not return a draft within 60 seconds of the DFO submitting the voice input, THEN THE GovTask_System SHALL display a message indicating that processing is taking longer than expected and SHALL display a cancel control.
4. WHEN the DFO activates the cancel control, THE GovTask_System SHALL abort the pending voice processing request within 2 seconds, SHALL not create a draft task, and SHALL return the DFO_Dashboard to the state that preceded the voice submission.
5. IF the voice processing pipeline fails or is aborted, THEN THE GovTask_System SHALL discard any partial transcription or formatting output and SHALL display an error indication identifying that the voice task was not created.

### Requirement 21: Notification Logging and Delivery Audit

**User Story:** As a DFO, I want a per-task and per-user log of all notification attempts, so that I can audit what was sent and diagnose missed messages.

#### Acceptance Criteria

1. WHEN a notification is created and queued for dispatch, THE Notification_Service SHALL persist a `notification` record containing `task_id`, recipient user identifier, creation timestamp, and `status` set to `pending`.
2. WHEN a DFO requests a task's notification log by `task_id`, THE Notification_Service SHALL return all `notification` records associated with that `task_id` ordered by `sent_at` ascending within 3 seconds, returning an empty list if no records exist for the supplied `task_id`.
3. WHEN a notification is dispatched, THE Notification_Service SHALL store the exact rendered message body, up to a maximum of 10,000 characters, on the corresponding `notification` record.
4. WHEN a notification is successfully delivered to its target channel, THE Notification_Service SHALL update the corresponding `notification` record's `status` to `sent` and record the dispatch timestamp in `sent_at`.
5. IF a notification dispatch does not succeed after a maximum of 3 retry attempts, THEN THE Notification_Service SHALL update the corresponding `notification` record's `status` to `failed`, record the final attempt timestamp, and store a failure reason indicating the cause of the last failed attempt.
6. WHEN a DFO requests a user's notification log by recipient user identifier, THE Notification_Service SHALL return all `notification` records associated with that user ordered by `sent_at` ascending within 3 seconds, returning an empty list if no records exist for the supplied user identifier.

### Requirement 22: Deployment Configuration

**User Story:** As a Super_Admin deploying the GovTask_System, I want a clearly defined deployment configuration, so that the system runs consistently on Railway and Vercel.

#### Acceptance Criteria

1. WHEN the backend process starts, THE GovTask_System SHALL validate that the environment variables `DATABASE_URL`, `JWT_SIGNING_KEY`, `FIREBASE_CREDENTIALS`, `OPENAI_API_KEY`, `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_FROM_SMS`, `TWILIO_FROM_WHATSAPP`, `FIREBASE_STORAGE_BUCKET`, and `CORS_ALLOWED_ORIGINS` are each set to a non-empty, non-whitespace-only string before accepting any inbound request.
2. IF any required backend environment variable listed in criterion 1 is unset, empty, or whitespace-only at startup, THEN THE GovTask_System SHALL terminate the backend process with a non-zero exit status within 10 seconds of process start and emit an error message that identifies each missing variable by name.
3. WHEN the frontend build runs, THE GovTask_System SHALL validate that the environment variables `VITE_API_BASE_URL`, `VITE_FIREBASE_API_KEY`, `VITE_FIREBASE_AUTH_DOMAIN`, `VITE_FIREBASE_PROJECT_ID`, and `VITE_FIREBASE_STORAGE_BUCKET` are each set to a non-empty, non-whitespace-only string before producing build artifacts.
4. IF any required frontend environment variable listed in criterion 3 is unset, empty, or whitespace-only at build time, THEN THE GovTask_System SHALL terminate the build with a non-zero exit status, emit an error message that identifies each missing variable by name, and produce no deployable build artifacts.
5. WHEN a GET request is received at the `/healthz` endpoint, THE GovTask_System SHALL execute a database connectivity check and return an HTTP 200 response within 2 seconds if the database responds successfully to the connectivity check within 1 second.
6. IF the database connectivity check at the `/healthz` endpoint fails, raises an error, or does not respond within 1 second, THEN THE GovTask_System SHALL return an HTTP 503 response within 2 seconds with a body indicating that the database dependency is unhealthy.

# 🏦 SecureBank Pro - Complete System Workflow Diagram

## 📊 Overall System Architecture Flow

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           SECUREBANK PRO SYSTEM OVERVIEW                        │
└─────────────────────────────────────────────────────────────────────────────────┘
                                        │
                                        ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              USER ENTRY POINT                                   │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐     │
│  │   Browser   │───▶│    Login    │───▶│    Auth     │───▶│    Role     │     │
│  │   Access    │    │   Screen    │    │  Validation │    │ Detection   │     │
│  └─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘     │
└─────────────────────────────────────────────────────────────────────────────────┘
                                        │
                                        ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                            ROLE-BASED ROUTING                                   │
│                                                                                 │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌──────┐ │
│  │  BORROWER   │  │LOAN_OFFICER │  │DISBURSEMENT │  │ ACCOUNTANT  │  │ADMIN │ │
│  │   Routes    │  │   Routes    │  │   Routes    │  │   Routes    │  │Routes│ │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘  └──────┘ │
└─────────────────────────────────────────────────────────────────────────────────┘
```

---

## 🔄 Complete Loan Lifecycle Workflow

### **Phase 1: Application & Registration**
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   New User      │───▶│   Registration  │───▶│  Profile Setup  │
│   Arrives       │    │   Process       │    │   (Borrower)    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │              ┌─────────────────┐              │
         │              │   Database      │              │
         │              │   Operations:   │              │
         │              │   • Insert User │              │
         │              │   • Create Role │              │
         │              │   • Link Profile│              │
         │              └─────────────────┘              │
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Login &       │    │   Session       │    │   Dashboard     │
│   Authentication│    │   Management    │    │   Access        │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### **Phase 2: Loan Application Process**
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Borrower      │───▶│   Loan          │───▶│   Document      │
│   Dashboard     │    │   Application   │    │   Upload        │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │              ┌─────────────────┐              │
         │              │   Database      │              │
         │              │   Operations:   │              │
         │              │   • Insert Loan │              │
         │              │   • Store Docs  │              │
         │              │   • Set Status  │              │
         │              └─────────────────┘              │
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Application   │    │   Status:       │    │   Notification  │
│   Submitted     │    │   "APPLIED"     │    │   to Officers   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### **Phase 3: Review & Decision Process**
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Loan Officer  │───▶│   Application   │───▶│   Document      │
│   Login         │    │   Queue         │    │   Review        │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │              ┌─────────────────┐              │
         │              │   Database      │              │
         │              │   Operations:   │              │
         │              │   • Fetch Apps  │              │
         │              │   • Get Docs    │              │
         │              │   • User Details│              │
         │              └─────────────────┘              │
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Credit        │    │   Decision      │    │   Status        │
│   Assessment    │    │   Making        │    │   Update        │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   APPROVED      │    │   REJECTED      │    │   EMI Schedule  │
│   Status        │    │   Status        │    │   Generation    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### **Phase 4: Disbursement Process**
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  Disbursement   │───▶│   Approved      │───▶│   Fund          │
│  Officer Login  │    │   Loans Queue   │    │   Processing    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │              ┌─────────────────┐              │
         │              │   Database      │              │
         │              │   Operations:   │              │
         │              │   • Update Loan │              │
         │              │   • Create      │              │
         │              │     Ledger      │              │
         │              └─────────────────┘              │
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   DISBURSED     │    │   Ledger Entry  │    │   Borrower      │
│   Status        │    │   Created       │    │   Notification  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### **Phase 5: Repayment & Monitoring**
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Borrower      │───▶│   EMI Schedule  │───▶│   Payment       │
│   Dashboard     │    │   View          │    │   Processing    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │              ┌─────────────────┐              │
         │              │   Database      │              │
         │              │   Operations:   │              │
         │              │   • Get Schedule│              │
         │              │   • Process Pay │              │
         │              │   • Update      │              │
         │              │     Status      │              │
         │              └─────────────────┘              │
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Payment       │    │   Schedule      │    │   Ledger        │
│   Confirmation  │    │   Updated       │    │   Entry         │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

---

## 🎭 Role-Based Workflow Details

### **1. 🏠 BORROWER Workflow**
```
Login ──▶ Dashboard ──▶ Apply Loan ──▶ Upload Docs ──▶ Track Status
  │           │             │             │              │
  │           ▼             ▼             ▼              ▼
  │      View Loans    Fill Form    Secure Upload   Status Check
  │           │             │             │              │
  │           ▼             ▼             ▼              ▼
  │      EMI Schedule  Submit App    File Storage   Notifications
  │           │             │             │              │
  │           ▼             ▼             ▼              ▼
  └────▶ Make Payment ◀─ Approved ◀─ Documents ◀─ Officer Review
              │
              ▼
         Payment Success ──▶ Update Records ──▶ Loan Progress
```

### **2. 👨‍💼 LOAN OFFICER Workflow**
```
Login ──▶ Pending Queue ──▶ Review App ──▶ Check Docs ──▶ Decision
  │           │               │             │              │
  │           ▼               ▼             ▼              ▼
  │      Filter Apps     Get Details   View Files    Approve/Reject
  │           │               │             │              │
  │           ▼               ▼             ▼              ▼
  │      Sort by Date   Credit Check   Verify Docs   Add Notes
  │           │               │             │              │
  │           ▼               ▼             ▼              ▼
  └────▶ Generate EMI ◀─ If Approved ◀─ Assessment ◀─ Final Review
              │
              ▼
         Schedule Created ──▶ Notify Disbursement ──▶ Update Status
```

### **3. 💰 DISBURSEMENT OFFICER Workflow**
```
Login ──▶ Approved Queue ──▶ Verify Details ──▶ Process Funds ──▶ Confirm
  │           │                 │                 │               │
  │           ▼                 ▼                 ▼               ▼
  │      Get Approved      Check Amount      Fund Transfer   Update DB
  │           │                 │                 │               │
  │           ▼                 ▼                 ▼               ▼
  │      Sort by Date     Verify Account    Bank Process    Ledger Entry
  │           │                 │                 │               │
  │           ▼                 ▼                 ▼               ▼
  └────▶ Create Record ◀─ Validation ◀─── Transaction ◀─ Disbursement
              │
              ▼
         Status: DISBURSED ──▶ Notify Borrower ──▶ Start EMI Schedule
```

### **4. 📊 ACCOUNTANT Workflow**
```
Login ──▶ Reports Menu ──▶ Generate Reports ──▶ Analyze Data ──▶ Export
  │           │               │                 │               │
  │           ▼               ▼                 ▼               ▼
  │      Select Type     Overdue EMIs      Review Trends    PDF/Excel
  │           │               │                 │               │
  │           ▼               ▼                 ▼               ▼
  │      Date Range      Outstanding       Calculate Metrics  Save File
  │           │               │                 │               │
  │           ▼               ▼                 ▼               ▼
  └────▶ Collection ◀─ Penalty Reports ◀─ Performance ◀─ Management
              │
              ▼
         Action Items ──▶ Notify Management ──▶ Follow-up Tasks
```

### **5. 🔧 ADMIN Workflow**
```
Login ──▶ System Overview ──▶ User Management ──▶ DB Maintenance ──▶ Config
  │           │                   │                 │                │
  │           ▼                   ▼                 ▼                ▼
  │      Dashboard          Add/Edit Users     Run Cleanup      Settings
  │           │                   │                 │                │
  │           ▼                   ▼                 ▼                ▼
  │      Monitor Stats      Role Assignment    Optimize DB      Security
  │           │                   │                 │                │
  │           ▼                   ▼                 ▼                ▼
  └────▶ System Health ◀─ Permission Control ◀─ Backup Data ◀─ Updates
              │
              ▼
         Performance ──▶ Error Monitoring ──▶ System Alerts
```

---

## 🗄️ Database Interaction Flow

### **Query Execution Pipeline**
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   User Action   │───▶│   Flask Route   │───▶│   Database      │
│   (Frontend)    │    │   (Backend)     │    │   Query         │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Form Data     │    │   Validation    │    │   MySQL         │
│   Submission    │    │   & Security    │    │   Execution     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Response      │◀───│   Template      │◀───│   Result        │
│   to User       │    │   Rendering     │    │   Processing    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### **Transaction Flow (Payment Example)**
```
┌─────────────────┐
│   START         │
│   TRANSACTION   │
└─────────────────┘
         │
         ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Insert        │───▶│   Update        │───▶│   Insert        │
│   Repayment     │    │   Schedule      │    │   Ledger        │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Success?      │    │   Success?      │    │   Success?      │
│   Yes/No        │    │   Yes/No        │    │   Yes/No        │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐              │              ┌─────────────────┐
│   COMMIT        │◀─────────────┼─────────────▶│   ROLLBACK      │
│   TRANSACTION   │              │              │   TRANSACTION   │
└─────────────────┘              │              └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Success       │    │   Partial       │    │   Error         │
│   Response      │    │   Failure       │    │   Response      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

---

## 🔄 System State Transitions

### **Loan Status State Machine**
```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   APPLIED   │───▶│  APPROVED   │───▶│ DISBURSED   │───▶│   CLOSED    │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
       │                   │                   │
       ▼                   │                   │
┌─────────────┐            │                   │
│  REJECTED   │            │                   │
└─────────────┘            │                   │
                           ▼                   ▼
                    ┌─────────────┐    ┌─────────────┐
                    │  CANCELLED  │    │  DEFAULTED  │
                    └─────────────┘    └─────────────┘
```

### **EMI Status Flow**
```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   PENDING   │───▶│    PAID     │───▶│  COMPLETED  │
└─────────────┘    └─────────────┘    └─────────────┘
       │
       ▼
┌─────────────┐    ┌─────────────┐
│    LATE     │───▶│  PENALTY    │
└─────────────┘    └─────────────┘
       │                   │
       ▼                   ▼
┌─────────────┐    ┌─────────────┐
│  OVERDUE    │    │   WAIVED    │
└─────────────┘    └─────────────┘
```

---

## 📊 Performance & Monitoring Flow

### **System Health Monitoring**
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Database      │───▶│   Application   │───▶│   User          │
│   Monitoring    │    │   Performance   │    │   Experience    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Query Times   │    │   Response      │    │   Page Load     │
│   Connection    │    │   Times         │    │   Times         │
│   Pool Status   │    │   Error Rates   │    │   Success Rate  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Alerts &      │    │   Performance   │    │   User          │
│   Notifications │    │   Optimization  │    │   Satisfaction  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

---

## 🎯 Complete System Integration

### **End-to-End Process Flow**
```
USER REGISTRATION ──▶ PROFILE CREATION ──▶ LOAN APPLICATION ──▶ DOCUMENT UPLOAD
        │                     │                    │                   │
        ▼                     ▼                    ▼                   ▼
   Database Entry      Borrower Profile      Loan Record        File Storage
        │                     │                    │                   │
        ▼                     ▼                    ▼                   ▼
OFFICER REVIEW ──▶ CREDIT ASSESSMENT ──▶ APPROVAL DECISION ──▶ EMI GENERATION
        │                     │                    │                   │
        ▼                     ▼                    ▼                   ▼
   Queue System        Risk Analysis        Status Update      Schedule Creation
        │                     │                    │                   │
        ▼                     ▼                    ▼                   ▼
DISBURSEMENT ──▶ FUND TRANSFER ──▶ LEDGER ENTRY ──▶ REPAYMENT TRACKING
        │                     │                    │                   │
        ▼                     ▼                    ▼                   ▼
   Fund Release        Bank Process        Audit Trail        EMI Collection
        │                     │                    │                   │
        ▼                     ▼                    ▼                   ▼
LOAN MONITORING ──▶ PENALTY MANAGEMENT ──▶ REPORTING ──▶ LOAN CLOSURE
        │                     │                    │                   │
        ▼                     ▼                    ▼                   ▼
   Status Tracking      Late Fee Calc      Analytics        Final Settlement
```

---

*This comprehensive workflow diagram illustrates the complete SecureBank Pro system flow, from user registration through loan closure, showing all role interactions, database operations, and system processes.*

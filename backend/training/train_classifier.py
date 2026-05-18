"""
Fine-tuning script for Legal-BERT multi-task risk classifier.
Trains on CUAD dataset for risk category + severity prediction.

Usage:
    python train_classifier.py

Requirements:
    - GPU with 4GB+ VRAM
    - CUAD dataset in ../data/cuad/
"""
import os
import json
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from torch.cuda.amp import autocast, GradScaler
from transformers import AutoTokenizer, AutoModel, get_linear_schedule_with_warmup
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, f1_score
import numpy as np

# Config
MODEL_NAME = "nlpaueb/legal-bert-base-uncased"
MAX_LENGTH = 512
BATCH_SIZE = 4
GRAD_ACCUMULATION = 4
EPOCHS = 8
LR = 2e-5
WEIGHT_DECAY = 0.01
WARMUP_RATIO = 0.1

RISK_CATEGORIES = ["liability", "indemnity", "termination", "ip_risk", "non_compete", "confidentiality", "no_risk"]
SEVERITY_LEVELS = ["low", "medium", "high", "critical"]

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"Using device: {DEVICE}")


class LegalRiskDataset(Dataset):
    def __init__(self, texts, categories, severities, tokenizer, max_length=512):
        self.texts = texts
        self.categories = categories
        self.severities = severities
        self.tokenizer = tokenizer
        self.max_length = max_length

    def __len__(self):
        return len(self.texts)

    def __getitem__(self, idx):
        encoding = self.tokenizer(
            self.texts[idx],
            max_length=self.max_length,
            padding="max_length",
            truncation=True,
            return_tensors="pt"
        )
        return {
            "input_ids": encoding["input_ids"].squeeze(),
            "attention_mask": encoding["attention_mask"].squeeze(),
            "category_label": torch.tensor(self.categories[idx], dtype=torch.long),
            "severity_label": torch.tensor(self.severities[idx], dtype=torch.long),
        }


class LegalRiskClassifier(nn.Module):
    def __init__(self, model_name=MODEL_NAME):
        super().__init__()
        self.bert = AutoModel.from_pretrained(model_name)
        self.dropout = nn.Dropout(0.1)
        self.category_head = nn.Linear(768, len(RISK_CATEGORIES))
        self.severity_head = nn.Linear(768, len(SEVERITY_LEVELS))

    def forward(self, input_ids, attention_mask):
        outputs = self.bert(input_ids=input_ids, attention_mask=attention_mask)
        cls_output = self.dropout(outputs.last_hidden_state[:, 0, :])
        category_logits = self.category_head(cls_output)
        severity_logits = self.severity_head(cls_output)
        return category_logits, severity_logits


def load_training_data():
    """Load training data from JSON file."""
    data_path = os.path.join(os.path.dirname(__file__), "..", "data", "training_data.json")

    if not os.path.exists(data_path):
        print("Training data not found. Creating synthetic dataset for demo...")
        create_synthetic_dataset(data_path)

    with open(data_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    texts = [item["text"] for item in data]
    categories = [RISK_CATEGORIES.index(item["category"]) for item in data]
    severities = [SEVERITY_LEVELS.index(item["severity"]) for item in data]

    return texts, categories, severities


def create_synthetic_dataset(output_path):
    """Create a synthetic training dataset for demonstration."""
    data = []

    # Liability examples
    liability_texts = [
        "The Contractor shall be solely liable for any and all damages, losses, costs, and expenses arising from or related to the performance of services under this Agreement.",
        "The Vendor assumes full liability for any claims, damages, or injuries caused by the products delivered under this contract.",
        "The Service Provider bears all risk and responsibility for any damage to Client's property during the course of service delivery.",
        "In no event shall the Client be liable to the Contractor for any indirect, incidental, or consequential damages.",
        "The Contractor's liability under this Agreement shall not be limited and shall extend to all foreseeable and unforeseeable damages.",
    ]
    for text in liability_texts:
        data.append({"text": text, "category": "liability", "severity": "high"})

    # Indemnity examples
    indemnity_texts = [
        "The Contractor shall indemnify, defend, and hold harmless the Client from and against all claims, damages, losses, and expenses arising from Contractor's negligence.",
        "The Vendor agrees to indemnify the Company against all third-party claims of infringement of any intellectual property rights.",
        "The Service Provider shall keep indemnified the Client against any and all claims, costs, damages arising from breach of this Agreement.",
        "The Employee shall indemnify the Employer against all losses arising from the Employee's unauthorized actions or gross negligence.",
        "The Contractor shall bear all expenses and indemnify the Client from any claims resulting from defective workmanship.",
    ]
    for text in indemnity_texts:
        data.append({"text": text, "category": "indemnity", "severity": "high"})

    # Termination examples
    termination_texts = [
        "The Client may terminate this Agreement at any time with immediate effect upon written notice to the Contractor, without any obligation to provide cause.",
        "Either party may terminate this Agreement upon thirty days written notice if the other party materially breaches any provision hereof.",
        "The Company reserves the right to terminate this contract without cause upon providing 14 days advance written notice.",
        "This Agreement shall automatically terminate upon the occurrence of any insolvency event affecting either party.",
        "The Client may terminate for convenience at any time, and the Contractor shall not be entitled to any compensation for work not yet performed.",
    ]
    for text in termination_texts:
        data.append({"text": text, "category": "termination", "severity": "medium"})

    # IP Risk examples
    ip_texts = [
        "All intellectual property, inventions, and work product created by the Contractor during the term of this Agreement shall be the sole property of the Client.",
        "The Contractor hereby assigns all rights, title, and interest in any work product, including all patent rights, copyrights, and trade secrets to the Client.",
        "Any inventions or discoveries made by the Employee during employment shall be considered work for hire and shall belong exclusively to the Employer.",
        "The Contractor grants the Client an irrevocable, perpetual, worldwide license to use, modify, and sublicense all deliverables.",
        "All pre-existing intellectual property used in deliverables shall become the property of the Client upon delivery.",
    ]
    for text in ip_texts:
        data.append({"text": text, "category": "ip_risk", "severity": "high"})

    # Non-compete examples
    non_compete_texts = [
        "The Contractor shall not compete with the Client or provide similar services to any competitor for a period of two years following termination.",
        "During the term and for 18 months thereafter, the Employee shall not directly or indirectly engage in any business competitive with the Company.",
        "The Consultant agrees to exclusive engagement and shall not provide services to any other party in the same industry during the contract period.",
        "For a period of one year after termination, the Contractor shall not solicit any clients or employees of the Company.",
        "The non-compete restriction shall apply worldwide and cover all products and services similar to those of the Company.",
    ]
    for text in non_compete_texts:
        data.append({"text": text, "category": "non_compete", "severity": "medium"})

    # Confidentiality examples
    confidentiality_texts = [
        "The Receiving Party shall not disclose any Confidential Information to any third party without prior written consent of the Disclosing Party.",
        "All proprietary information, trade secrets, and business strategies shared during this engagement shall remain strictly confidential in perpetuity.",
        "The Contractor shall maintain strict confidentiality regarding all information received and shall return all materials upon termination.",
        "Confidentiality obligations under this Agreement shall survive termination and continue for a period of five years thereafter.",
        "Any unauthorized disclosure of confidential information shall result in immediate termination and the breaching party shall be liable for all resulting damages.",
    ]
    for text in confidentiality_texts:
        data.append({"text": text, "category": "confidentiality", "severity": "medium"})

    # No risk examples
    no_risk_texts = [
        "This Agreement is made and entered into as of the date first written above, by and between the parties identified herein.",
        "The Contractor shall perform the services described in Exhibit A in accordance with the timeline set forth therein.",
        "Payment shall be made within thirty days of receipt of a valid invoice, in accordance with the payment terms specified in Section 4.",
        "This Agreement shall be governed by and construed in accordance with the laws of the State of New York.",
        "Any notices required under this Agreement shall be sent to the addresses specified in the signature block below.",
        "This Agreement constitutes the entire agreement between the parties and supersedes all prior negotiations and agreements.",
        "This Agreement may be executed in counterparts, each of which shall be deemed an original.",
        "The headings in this Agreement are for convenience only and shall not affect interpretation.",
    ]
    for text in no_risk_texts:
        data.append({"text": text, "category": "no_risk", "severity": "low"})

    # Save
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"Created synthetic dataset with {len(data)} examples at {output_path}")


def train():
    print("Loading training data...")
    texts, categories, severities = load_training_data()

    print(f"Dataset: {len(texts)} samples")
    print(f"Category distribution: {dict(zip(RISK_CATEGORIES, [categories.count(i) for i in range(len(RISK_CATEGORIES))]))}")

    # Split
    train_texts, val_texts, train_cats, val_cats, train_sev, val_sev = train_test_split(
        texts, categories, severities, test_size=0.15, random_state=42, stratify=categories
    )

    # Tokenizer & datasets
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    train_dataset = LegalRiskDataset(train_texts, train_cats, train_sev, tokenizer, MAX_LENGTH)
    val_dataset = LegalRiskDataset(val_texts, val_cats, val_sev, tokenizer, MAX_LENGTH)

    train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=BATCH_SIZE)

    # Model
    model = LegalRiskClassifier().to(DEVICE)
    optimizer = torch.optim.AdamW(model.parameters(), lr=LR, weight_decay=WEIGHT_DECAY)

    total_steps = len(train_loader) * EPOCHS // GRAD_ACCUMULATION
    scheduler = get_linear_schedule_with_warmup(
        optimizer, num_warmup_steps=int(total_steps * WARMUP_RATIO), num_training_steps=total_steps
    )

    scaler = GradScaler()
    category_criterion = nn.CrossEntropyLoss()
    severity_criterion = nn.CrossEntropyLoss()

    best_f1 = 0.0
    save_dir = os.path.join(os.path.dirname(__file__), "..", "app", "models", "legal_bert")
    os.makedirs(save_dir, exist_ok=True)

    for epoch in range(EPOCHS):
        model.train()
        total_loss = 0
        optimizer.zero_grad()

        for step, batch in enumerate(train_loader):
            input_ids = batch["input_ids"].to(DEVICE)
            attention_mask = batch["attention_mask"].to(DEVICE)
            cat_labels = batch["category_label"].to(DEVICE)
            sev_labels = batch["severity_label"].to(DEVICE)

            with autocast():
                cat_logits, sev_logits = model(input_ids, attention_mask)
                loss = 0.6 * category_criterion(cat_logits, cat_labels) + 0.4 * severity_criterion(sev_logits, sev_labels)
                loss = loss / GRAD_ACCUMULATION

            scaler.scale(loss).backward()

            if (step + 1) % GRAD_ACCUMULATION == 0:
                scaler.step(optimizer)
                scaler.update()
                scheduler.step()
                optimizer.zero_grad()

            total_loss += loss.item() * GRAD_ACCUMULATION

        avg_loss = total_loss / len(train_loader)

        # Validation
        model.eval()
        all_cat_preds, all_cat_labels = [], []
        all_sev_preds, all_sev_labels = [], []

        with torch.no_grad():
            for batch in val_loader:
                input_ids = batch["input_ids"].to(DEVICE)
                attention_mask = batch["attention_mask"].to(DEVICE)

                with autocast():
                    cat_logits, sev_logits = model(input_ids, attention_mask)

                all_cat_preds.extend(torch.argmax(cat_logits, dim=-1).cpu().numpy())
                all_cat_labels.extend(batch["category_label"].numpy())
                all_sev_preds.extend(torch.argmax(sev_logits, dim=-1).cpu().numpy())
                all_sev_labels.extend(batch["severity_label"].numpy())

        cat_f1 = f1_score(all_cat_labels, all_cat_preds, average="weighted")
        sev_f1 = f1_score(all_sev_labels, all_sev_preds, average="weighted")

        print(f"Epoch {epoch+1}/{EPOCHS} | Loss: {avg_loss:.4f} | Cat F1: {cat_f1:.4f} | Sev F1: {sev_f1:.4f}")

        if cat_f1 > best_f1:
            best_f1 = cat_f1
            torch.save(model.state_dict(), os.path.join(save_dir, "best_model.pt"))
            print(f"  -> Saved best model (F1: {best_f1:.4f})")

    print(f"\nTraining complete. Best F1: {best_f1:.4f}")
    print("\nFinal Classification Report (Categories):")
    print(classification_report(all_cat_labels, all_cat_preds, target_names=RISK_CATEGORIES))


if __name__ == "__main__":
    train()

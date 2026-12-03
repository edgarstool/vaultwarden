#!/usr/bin/env bash
# EDGAR Vaultwarden · Oracle A1 部署腳本
# 區域: ap-osaka-1 · AD: NlXE:AP-OSAKA-1-AD-1
# 免費額度: A1 2 OCPU / 12 GB RAM（尚未使用）
# 網路: edgar-vcn (10.20.0.0/16), edgar-public subnet (10.20.1.0/24), edgar-igw
# 用法: ./deploy-a1.sh [create|destroy|status|ssh]
set -euo pipefail

COMPARTMENT="ocid1.compartment.oc1..aaaaaaaacdjaqk4brdqgrn3jkejoywm26ys7osarw6ytw3bhuo4om4ienrpq"
VCN="ocid1.vcn.oc1.ap-osaka-1.amaaaaaam47zapaa5bf5ogosmujzbcwisutqn2j64rrugttn5e4j7rrp6y5q"
SUBNET="ocid1.subnet.oc1.ap-osaka-1.aaaaaaaao4uiz6c3rwmtxqp6b2xm3cjdwbks25mdabmrklwit5pyiegqx3ba"
IGW="ocid1.internetgateway.oc1.ap-osaka-1.aaaaaaaap5a36mxrp63bm33arlkklj4yxrnndoscn3mpndggk2usc3zaiorq"
AD="NlXE:AP-OSAKA-1-AD-1"
IMAGE="ocid1.image.oc1.ap-osaka-1.aaaaaaaahhxvtb4r7npzbtqckbwqavslxtnmwotjt432ecxb4u3dargdiqoq"
SSH_KEY="ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIMbtG48pf8NbSARjmonTDHgl9yXzPhPk0Cm4lT2ge6n7"

INSTANCE_NAME="edgar-vw-a1"
INSTANCE_ID_FILE="/tmp/edgar-vw-a1-ocid.txt"

RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; NC='\033[0m'
log_info()  { echo -e "${GREEN}[INFO]${NC} $*"; }
log_warn()  { echo -e "${YELLOW}[WARN]${NC} $*"; }
log_error() { echo -e "${RED}[ERROR]${NC} $*"; }

# ─── 建立 Security List（Vaultwarden 所需端口）───
create_security_list() {
  log_info "Creating security list for Vaultwarden..."
  
  # 建立新 security list
  SL_ID=$(oci network security-list create \
    --compartment-id "$COMPARTMENT" \
    --vcn-id "$VCN" \
    --display-name "edgar-vw-sl" \
    --ingress-security-rules '[
      {"protocol":"6","source":"0.0.0.0/0","source-type":"CIDR_BLOCK","tcp-options":{"destination-port-range":{"min":22,"max":22}}},
      {"protocol":"6","source":"0.0.0.0/0","source-type":"CIDR_BLOCK","tcp-options":{"destination-port-range":{"min":80,"max":80}}},
      {"protocol":"6","source":"0.0.0.0/0","source-type":"CIDR_BLOCK","tcp-options":{"destination-port-range":{"min":443,"max":443}}},
      {"protocol":"6","source":"10.20.0.0/16","source-type":"CIDR_BLOCK","tcp-options":{"destination-port-range":{"min":8222,"max":8222}}},
      {"protocol":"6","source":"10.20.0.0/16","source-type":"CIDR_BLOCK","tcp-options":{"destination-port-range":{"min":8443,"max":8443}}},
      {"protocol":"6","source":"0.0.0.0/0","source-type":"CIDR_BLOCK","tcp-options":{"destination-port-range":{"min":5432,"max":5432}}},
      {"protocol":"1","source":"0.0.0.0/0","source-type":"CIDR_BLOCK","icmp-options":{"type":3,"code":4}}
    ]' \
    --egress-security-rules '[{"protocol":"all","destination":"0.0.0.0/0","destination-type":"CIDR_BLOCK"}]' \
    --output json 2>&1 | grep -o '"id":"[^"]*"' | head -1 | cut -d'"' -f4)
  
  echo "$SL_ID"
}

# ─── 建立 A1.Flex 實例 ───
create_instance() {
  local sl_id="$1"
  log_info "Creating A1.Flex instance (1 OCPU / 6 GB RAM)..."
  
  # 先建立新 subnet（避免影響 E2）
  # 使用現有 edgar-public subnet 但需要新的 security list
  # 由於 subnet security-list-ids 是列表，我們需要更新 subnet
  # 為了不影響 E2，改為建立新 subnet
  
  log_info "Creating new subnet for Vaultwarden..."
  SUBNET_ID=$(oci network subnet create \
    --compartment-id "$COMPARTMENT" \
    --vcn-id "$VCN" \
    --display-name "edgar-vw-subnet" \
    --cidr-block "10.20.2.0/24" \
    --route-table-id "$(oci network route-table list --compartment-id $COMPARTMENT --vcn-id $VCN --output json 2>&1 | grep -o '"id":"ocid1.routetable[^"]*"' | head -1 | cut -d'"' -f4)" \
    --security-list-ids "[\"$sl_id\"]" \
    --dhcp-options-id "$(oci network subnet get --subnet-id $SUBNET --output json 2>&1 | grep -o '"dhcp-options-id":"[^"]*"' | head -1 | cut -d'"' -f4)" \
    --output json 2>&1 | grep -o '"id":"[^"]*"' | head -1 | cut -d'"' -f4)
  
  log_info "Subnet created: $SUBNET_ID"
  
  # 建立實例
  INSTANCE_ID=$(oci compute instance launch \
    --compartment-id "$COMPARTMENT" \
    --availability-domain "$AD" \
    --display-name "$INSTANCE_NAME" \
    --shape '{"name":"VM.Standard.A1.Flex","ocpu":1,"memoryInGBs":6}' \
    --image-id "$IMAGE" \
    --subnet-id "$SUBNET_ID" \
    --ssh-authorized-keys "$SSH_KEY" \
    --output json 2>&1)
  
  # 提取 OCID
  OCID=$(echo "$INSTANCE_ID" | grep -o '"id":"ocid1.instance[^"]*"' | head -1 | cut -d'"' -f4)
  PUBLIC_IP=$(echo "$INSTANCE_ID" | grep -o '"public-ip":"[^"]*"' | head -1 | cut -d'"' -f4)
  
  echo "$OCID" > "$INSTANCE_ID_FILE"
  log_info "Instance created: $OCID"
  log_info "Public IP: ${PUBLIC_IP:-pending}"
}

# ─── 主要流程 ───
case "${1:-status}" in
  create)
    log_warn "This will create a new Oracle A1.Flex instance (free tier eligible)."
    read -p "Type 'YES CREATE' to confirm: " confirm
    if [ "$confirm" != "YES CREATE" ]; then
      log_info "Aborted"
      exit 1
    fi
    
    SL_ID=$(create_security_list)
    log_info "Security List: $SL_ID"
    create_instance "$SL_ID"
    ;;
    
  status)
    if [ -f "$INSTANCE_ID_FILE" ]; then
      OCID=$(cat "$INSTANCE_ID_FILE")
      log_info "Checking instance: $OCID"
      oci compute instance get --instance-id "$OCID" --output table 2>&1 | head -20
    else
      log_warn "No instance tracked. Run: $0 create"
    fi
    ;;
    
  ssh)
    if [ -f "$INSTANCE_ID_FILE" ]; then
      OCID=$(cat "$INSTANCE_ID_FILE")
      IP=$(oci compute instance list-vnics --instance-id "$OCID" --output json 2>&1 | grep -o '"public-ip":"[^"]*"' | head -1 | cut -d'"' -f4)
      log_info "SSH to $IP"
      ssh -o ConnectTimeout=10 edgar@"$IP"
    else
      log_error "No instance tracked"
      exit 1
    fi
    ;;
    
  destroy)
    if [ -f "$INSTANCE_ID_FILE" ]; then
      OCID=$(cat "$INSTANCE_ID_FILE")
      log_warn "Destroying instance $OCID"
      read -p "Type 'YES DESTROY' to confirm: " confirm
      if [ "$confirm" != "YES DESTROY" ]; then
        log_info "Aborted"
        exit 1
      fi
      oci compute instance terminate --instance-id "$OCID" --output json
      rm -f "$INSTANCE_ID_FILE"
      log_info "Instance destroyed"
    else
      log_error "No instance tracked"
      exit 1
    fi
    ;;
    
  *)
    echo "Usage: $0 {create|status|ssh|destroy}"
    echo ""
    echo "Oracle A1 capacity verified: 2 OCPU / 12 GB available (free tier)."
    echo "Region: ap-osaka-1 | AD: NlXE:AP-OSAKA-1-AD-1"
    echo "VCN: edgar-vcn (10.20.0.0/16)"
    exit 1
    ;;
esac

# Configuration
AWS_REGION="us-west-2"
AWS_ACCOUNT_ID="650251712107"
NAMESPACE="ssarvepalli"  # Your namespace from the output
IMAGE_NAME="project"
ECR_REPO="${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com/${NAMESPACE}/${IMAGE_NAME}"

# Get short git commit hash
GIT_HASH=$(git rev-parse --short HEAD)
IMAGE_TAG="${ECR_REPO}:${GIT_HASH}"

echo "Building image: ${IMAGE_NAME}"
echo "Tagging for ECR: ${IMAGE_TAG}"

# Build the Docker image with local name
#docker build -t ${IMAGE_NAME}:latest .

docker build --platform linux/amd64 -t ${IMAGE_NAME}:${GIT_HASH} .

# Tag the image for ECR
#docker tag ${IMAGE_NAME}:latest ${IMAGE_TAG}
docker tag ${IMAGE_NAME}:${GIT_HASH} ${IMAGE_TAG}

# Login to ECR
aws ecr get-login-password --region ${AWS_REGION} --profile ucberkeley-student | \
    docker login --username AWS --password-stdin ${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com

# Create ECR repository if it doesn't exist
aws ecr create-repository \
    --repository-name ${NAMESPACE}/${IMAGE_NAME} \
    --region ${AWS_REGION} \
    --profile ucberkeley-student 2>/dev/null || echo "Repository already exists"

# Push the image
docker push ${IMAGE_TAG}

echo "Successfully pushed: ${IMAGE_TAG}"
echo "Update your deployment files with this image tag"


 # Configuration
# AWS_REGION="us-west-2"
# AWS_ACCOUNT_ID="650251712107"
# NAMESPACE="ssarvepalli"  # Replace with your name
# IMAGE_NAME="lab"
# ECR_REPO="${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com/${NAMESPACE}/${IMAGE_NAME}"

# # Get short git commit hash
# GIT_HASH=$(git rev-parse --short HEAD)
# IMAGE_TAG="${ECR_REPO}:${GIT_HASH}"

# # # FQDN = Fully-Qualified Domain Name
# # IMAGE_NAME=lab
# # ECR_DOMAIN=650251712107.dkr.ecr.us-west-2.amazonaws.com
# # IMAGE_FQDN="${ECR_DOMAIN}/${NAMESPACE}/${IMAGE_NAME}"
# # IMAGE_TAG=1234

# # Build the Docker image
# docker build -t ${IMAGE_TAG} .
# z
# # Tag the image for ECR
# docker tag ${IMAGE_NAME}:latest ${IMAGE_TAG}

# # Login to ECR
# aws ecr get-login-password --region ${AWS_REGION} --profile ucberkeley-student | \
#     docker login --username AWS --password-stdin ${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com

# # Create ECR repository if it doesn't exist
# aws ecr create-repository \
#     --repository-name ${NAMESPACE}/${IMAGE_NAME} \
#     --region ${AWS_REGION} \
#     --profile ucberkeley-student 2>/dev/null || echo "Repository already exists"

# # Push the image
# docker push ${IMAGE_TAG}

# # aws ecr get-login-password --region us-west-2 --profile ucberkeley-student | \
# # docker login --username AWS --password-stdin 650251712107.dkr.ecr.us-west-2.amazonaws.com

# # docker tag ${IMAGE_NAME} ${IMAGE_FQDN}:${IMAGE_TAG}
# # docker push ${IMAGE_FQDN}:${IMAGE_TAG}
# #docker pull ${IMAGE_FQDN}:${IMAGE_TAG}

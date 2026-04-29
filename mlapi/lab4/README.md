**Project Background** <br>

Lab 4 is about deploying a FastAPI machine learning application to both local Minikube (development mode) and AWS EKS (production mode) using Kustomize and Istio. Kustomize allows us to customize the base files for different deployment environments. Istio is the service mesh that helps with traffic management and observing the runtime behavior of the deployed application and can be integrated with Prometheus and Grafana for monitoring and troubleshooting. 

**Development Setup**
Prerequisites/Installations:
1. Python 3.13+
2. Poetry package for dependency management 
3. Docker for containerization
4. Minikube and kubectl installed for Kubernetes deployment 
5. AWS CLI

How to deploy model to the cloud: <br>
**AWS Authentification Setup**   <br>
1. Configure AWS SSO : ```aws configure sso --profile ucberkeley-sso```
    SSO Session Name: ucb
    SSO start URL: https://ucberkeley.awsapps.com/start/#/
    SSO region: us-west-2
    Select: iSchool-DataSci-Students
    Default region: us-west-2
    Output format: json
2. Test authentification: ```aws sts get-caller-identity --profile ucberkeley-student```
 

**Running the Application**  <br>
Development Mode: <br>
1. Start minikube for local development:```minikube start``` and ```kubectl config use-context minikube```
2. Build docker image into minikube: ```docker build -t lab4-api:latest .```
3. Deploy to minikube: ```kubectl apply -k .k8s/overlays/dev```  
4. Verify deployment status: ```kubectl get pods``` 
5. Access and test prediction API locally: ```curl http://localhost:8080/health```
6.  7. Clean up the kubernetes cluster:
 ```kubectl delete all --all -n w255``` <br>
 ```kubectl delete namespace w255``` <br>
 ```minikube stop```


Production Mode: <br>
1. Authenticate to EKS cluster: ```aws eks update-kubeconfig --name datasci255-eks --profile ucberkeley-student```
2. Change to EKS cluster context: ```kubectl config use-context arn:aws:eks:us-west-2:650251712107:cluster/datasci255-eks```
3. Login to ECR repository: ```aws ecr get-login-password --region us-west-2 --profile ucberkeley-student | docker login --username AWS --password-stdin 650251712107.dkr.ecr.us-west-2.amazonaws.com```
4. Login: ```aws sso login --profile ucberkeley-sso```
5. Develop the build-push bash script to build and push Docker image to the ECR repository. 
    ```chmod +x build-push.sh```
    ```./build-push.sh```
6. Update the prod kustomization file with the generated image tag and make updates to all the other dev and prod overlays to set up deployment pods and services.
7. Apply the changes made to the kustomize overlays files in dev and prod: ```kubectl kustomize .k8s/overlays/prod``` and then ```kubectl apply -k .k8s/overlays/prod```
8. Check the status of deployment pods to ensure they are all running correctly: ```kubectl get pods```
9. Run and test production API:
 ```curl -X 'POST' \
  "https://${NAMESPACE}.mids255.com/lab/bulk-predict" \
  -L -H 'Content-Type: application/json' \
  -d '{
    "houses": [
      {
        "MedInc": 8.3252,
        "HouseAge": 42,
        "AveRooms": 6.98,
        "AveBedrms": 1.02,
        "Population": 322,
        "AveOccup": 2.55,
        "Latitude": 37.88,
        "Longitude": -122.23
      },
      {
        "MedInc": 7.5,
        "HouseAge": 35,
        "AveRooms": 6.0,
        "AveBedrms": 1.0,
        "Population": 500,
        "AveOccup": 3.0,
        "Latitude": 37.5,
        "Longitude": -122.0
      }
    ]
  }'```




 
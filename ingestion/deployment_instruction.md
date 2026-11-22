Steps to follow to deploy the lambda function (PowerShell)

Since deployment.zip is bigger than 50MB, it needs to be stored in S3. The Lambda function then points to it.
Currently, the lambda function is setup to run daily at 23 UTC.

1. ```Remove-Item -Recurse -Force -ErrorAction SilentlyContinue package, deployment.zip```  

2. ```New-Item -ItemType Directory -Path package | Out-Null```  

3. ```py -m pip install  `
   --platform manylinux2014_x86_64 `
   --target .\package `
   --implementation cp `
   --python-version 3.12 `
   --only-binary=:all: `
   yfinance```    

4. ```Copy-Item .\lambda_function.py -Destination .\package\```  

5. ```py -c "import shutil; shutil.make_archive('deployment', 'zip', 'package')"```  

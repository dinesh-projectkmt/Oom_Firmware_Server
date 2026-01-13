#!/bin/bash

# Step 1: Product name
read -p "Enter Product Name: " product
echo "Product entered: $product"

# Step 2 & 3: Create or enter product folder
if [ -d "$product" ]; then
    echo "Product folder exists. Entering: $product"
else
    echo "Product folder does not exist. Creating: $product"
    mkdir "$product"
fi

cd "$product" || exit 1
echo "Current path: $(pwd)"

# Step 4: Version
read -p "Enter Version: " version
echo "Version entered: $version"

# Step 5 & 6: Create or enter version folder
if [ -d "$version" ]; then
    echo "Version folder exists. Entering: $version"
else
    echo "Version folder does not exist. Creating: $version"
    mkdir "$version"
fi

cd "$version" || exit 1
echo "Final path: $(pwd)"

echo "clone the repository from github"
git clone git@github.com:dinesh-projectkmt/Oom-Patch.git

echo "go to the repository folder"
cd Oom-Patch

echo "repository has been created, check the branch"
git branch -a

if [ "$product" == "Lead_2N" ]; then
    echo "You selected product Lead 2N"
    git checkout -b release/lead-2/v1.1.0.0 origin/release/lead-2/v1.1.0.0

elif [ "$product" == "Lead_2" ]; then
    echo "You selected product Lead 2"
    git checkout -b release/lead-2/v1.0.0.0 origin/release/lead-2/v1.0.0.0

elif [ "$product" == "Lead_7" ]; then
    echo "You selected product Lead 7"
    git checkout -b release/lead-7/v1.0.0.0 origin/release/lead-7/v1.0.0.0

elif [ "$product" == "Lead_12" ]; then
    echo "You selected product Lead 12"
    git checkout -b dev/lead-12/v1.0.1.0 origin/dev/lead-12/v1.0.1.0

elif [ "$product" == "Lead_12N" ]; then
    echo "You selected product Lead 12N"
    git checkout -b dev/lead-12/v1.0.0.0 origin/dev/lead-12/v1.1.0.0

else
    echo "❌ Unknown product name: $product"
fi

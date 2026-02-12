# Use an official Python runtime as a parent image
FROM python:3.9-slim

# Set the working directory in the container
WORKDIR /app

# Copy the specific backend and frontend requirements first (if they existed separately)
# checking current structure, we have a unified requirements.txt now
COPY requirements.txt .

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . .

# Expose ports
# Streamlit (will be the main entrypoint)
EXPOSE 8501
# Backend (internal usage)
EXPOSE 8000

# Make entrypoint executable
RUN chmod +x entrypoint.sh

# Run entrypoint.sh
CMD ["./entrypoint.sh"]

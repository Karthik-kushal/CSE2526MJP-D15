export type UserRole = 'doctor' | 'radiologist' | 'admin' | 'patient';

export interface User {
  user_id: string;
  username: string;
  email?: string;
  role: UserRole;
}

export interface AuthResponse {
  success: boolean;
  token: string;
  user_id: string;
  role: UserRole;
  expires_at?: string;
}

export interface MedicalImage {
  image_id: string;
  filename: string;
  patient_id: string;
  hospital_id?: string;
  upload_date: string;
  image_type: string;
  upload_by?: string;
  watermarked: boolean;
}

export interface DiagnosisResult {
  success: boolean;
  result: 'NORMAL' | 'PNEUMONIA';
  confidence: number;
}

export interface WatermarkVerification {
  success: boolean;
  watermark_verified: boolean;
}
